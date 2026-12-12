from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from apps.audit.services import record_event
from apps.core.exceptions import (
    CapacityExceeded,
    DuplicateApplication,
    InvalidTransition,
)
from apps.notifications.services import notify
from apps.postings.models import Posting
from apps.students.models import StudentProfile
from apps.students.services import current_cv, profile_missing_items

from .models import Application, ApplicationStatusHistory, Interview

S = Application.Status
MAX_COVER_NOTE = 1000
MAX_NOTE = 500

ALLOWED = {
    S.SUBMITTED: {S.UNDER_REVIEW, S.REJECTED, S.WITHDRAWN},
    S.UNDER_REVIEW: {S.SHORTLISTED, S.REJECTED, S.WITHDRAWN},
    S.SHORTLISTED: {S.INTERVIEW_SCHEDULED, S.SELECTED, S.REJECTED, S.WITHDRAWN},
    S.INTERVIEW_SCHEDULED: {S.SELECTED, S.REJECTED, S.WITHDRAWN},
}
# Statuses an employer can set directly. INTERVIEW_SCHEDULED needs interview details.
EMPLOYER_ACTIONS = [S.UNDER_REVIEW, S.SHORTLISTED, S.SELECTED, S.REJECTED]


def employer_actions(application):
    allowed = ALLOWED.get(application.status, set())
    return [(s.value, s.label) for s in EMPLOYER_ACTIONS if s in allowed]


def can_withdraw(application):
    return S.WITHDRAWN in ALLOWED.get(application.status, set())


def build_snapshot(profile, cv):
    return {
        "student_id": profile.student_id,
        "full_name": profile.user.full_name,
        "email": profile.user.email,
        "phone": profile.phone,
        "degree_program": profile.degree_program,
        "semester": profile.semester,
        "cgpa": str(profile.cgpa) if profile.cgpa is not None else None,
        "bio": profile.bio,
        "skills": sorted(profile.skills.values_list("name", flat=True)),
        "cv": {
            "version_number": cv.version_number,
            "original_filename": cv.original_filename,
            "sha256": cv.sha256,
            "size_bytes": cv.size_bytes,
        },
        "captured_at": timezone.now().isoformat(),
    }


def _lock(application_id):
    """Lock the posting first, then the application (consistent order avoids deadlocks)."""
    try:
        posting_id = Application.objects.values_list("posting_id", flat=True).get(
            pk=application_id
        )
    except Application.DoesNotExist:
        raise InvalidTransition("Application not found.") from None
    posting = (
        Posting.objects.select_for_update(of=("self",))
        .select_related("company")
        .get(pk=posting_id)
    )
    application = (
        Application.objects.select_for_update(of=("self",))
        .select_related("student__user")
        .get(pk=application_id)
    )
    return posting, application


def _require_owner(posting, actor):
    if posting.company.owner_id != actor.pk:
        raise InvalidTransition(
            "You can only manage applications for your own postings."
        )


def _assert_can_move(application, to_status):
    if to_status not in ALLOWED.get(application.status, set()):
        current = Application.Status(application.status).label
        target = Application.Status(to_status).label
        raise InvalidTransition(
            f"Cannot move an application from {current} to {target}."
        )


def _move(application, to_status, actor, note="", request=None, notify_party=True):
    _assert_can_move(application, to_status)
    from_status = application.status
    application.status = to_status
    application.save(update_fields=["status", "updated_at"])
    ApplicationStatusHistory.objects.create(
        application=application,
        from_status=from_status,
        to_status=to_status,
        actor=actor,
        note=note,
    )
    record_event(
        request,
        "application_status_changed",
        actor=actor,
        target=application,
        metadata={"from": str(from_status), "to": str(to_status)},
    )
    if notify_party:
        posting = application.posting
        if application.student.user_id == actor.pk:
            notify(
                posting.company.owner,
                "application_withdrawn",
                "Application withdrawn",
                f"{application.student.user.full_name} withdrew from {posting.title}.",
                reverse(
                    "applications:employer_application_detail", args=[application.pk]
                ),
            )
        else:
            notify(
                application.student.user,
                "application_status",
                "Application update",
                f"Your application for {posting.title} is now {Application.Status(to_status).label}.",
                reverse(
                    "applications:student_application_detail", args=[application.pk]
                ),
            )


@transaction.atomic
def apply(user, posting_id, cover_note="", request=None):
    profile = StudentProfile.objects.select_related("user").get(user=user)
    missing = profile_missing_items(profile)
    if missing:
        raise InvalidTransition(
            "Complete your profile before applying: " + ", ".join(missing) + "."
        )
    cover_note = (cover_note or "").strip()
    if len(cover_note) > MAX_COVER_NOTE:
        raise InvalidTransition(
            f"The cover note must be {MAX_COVER_NOTE} characters or fewer."
        )
    posting = Posting.objects.open().select_for_update().filter(pk=posting_id).first()
    if posting is None:
        raise InvalidTransition("This internship is not open for applications.")
    existing = Application.objects.filter(student=profile, posting=posting).first()
    if existing is not None:
        if existing.status == S.WITHDRAWN:
            raise DuplicateApplication(
                "You withdrew your application to this internship and cannot reapply."
            )
        raise DuplicateApplication("You have already applied to this internship.")
    cv = current_cv(profile)
    try:
        with transaction.atomic():
            application = Application.objects.create(
                student=profile,
                posting=posting,
                cv_version=cv,
                cover_note=cover_note,
                snapshot=build_snapshot(profile, cv),
            )
    except IntegrityError:
        raise DuplicateApplication(
            "You have already applied to this internship."
        ) from None
    ApplicationStatusHistory.objects.create(
        application=application, from_status="", to_status=S.SUBMITTED, actor=user
    )
    record_event(
        request,
        "application_submitted",
        actor=user,
        target=application,
        metadata={"posting_id": posting.pk},
    )
    notify(
        posting.company.owner,
        "application_submitted",
        "New application",
        f"{profile.user.full_name} applied to {posting.title}.",
        reverse("applications:employer_application_detail", args=[application.pk]),
    )
    return application


@transaction.atomic
def change_status(application_id, to_status, actor, note="", request=None):
    note = (note or "").strip()
    if len(note) > MAX_NOTE:
        raise InvalidTransition(f"The note must be {MAX_NOTE} characters or fewer.")
    if to_status == S.INTERVIEW_SCHEDULED:
        raise InvalidTransition(
            "Schedule an interview to move an application to that stage."
        )
    if to_status not in EMPLOYER_ACTIONS:
        raise InvalidTransition("That status change is not available.")
    posting, application = _lock(application_id)
    _require_owner(posting, actor)
    if to_status == S.SELECTED:
        _assert_can_move(application, S.SELECTED)
        filled = Application.objects.filter(posting=posting, status=S.SELECTED).count()
        if filled >= posting.positions:
            raise CapacityExceeded("All positions for this posting are already filled.")
        _move(application, S.SELECTED, actor, note, request)
        if filled + 1 >= posting.positions and posting.status != Posting.Status.CLOSED:
            posting.status = Posting.Status.CLOSED
            posting.save(update_fields=["status", "updated_at"])
            record_event(request, "posting_auto_closed", actor=actor, target=posting)
    else:
        _move(application, to_status, actor, note, request)
    return application


@transaction.atomic
def withdraw(application_id, user, request=None):
    _posting, application = _lock(application_id)
    if application.student.user_id != user.pk:
        raise InvalidTransition("You can only withdraw your own applications.")
    _move(application, S.WITHDRAWN, user, "", request)
    return application


@transaction.atomic
def schedule_interview(application_id, actor, data, request=None):
    posting, application = _lock(application_id)
    _require_owner(posting, actor)
    if application.status not in (S.SHORTLISTED, S.INTERVIEW_SCHEDULED):
        raise InvalidTransition(
            "Interviews can only be scheduled for shortlisted applicants."
        )
    if data["scheduled_at"] <= timezone.now():
        raise InvalidTransition("The interview must be scheduled in the future.")
    rescheduled = application.status == S.INTERVIEW_SCHEDULED
    interview = Interview.objects.create(
        application=application,
        scheduled_at=data["scheduled_at"],
        mode=data["mode"],
        location_or_link=data["location_or_link"],
        notes=data.get("notes", ""),
        created_by=actor,
    )
    if not rescheduled:
        _move(
            application, S.INTERVIEW_SCHEDULED, actor, "", request, notify_party=False
        )
    record_event(
        request,
        "interview_scheduled",
        actor=actor,
        target=application,
        metadata={"rescheduled": rescheduled, "interview_id": interview.pk},
    )
    when = timezone.localtime(interview.scheduled_at).strftime("%d %b %Y, %H:%M")
    notify(
        application.student.user,
        "interview_scheduled",
        "Interview rescheduled" if rescheduled else "Interview scheduled",
        f"{posting.title}: {when} ({interview.get_mode_display()}), {interview.location_or_link}",
        reverse("applications:student_application_detail", args=[application.pk]),
    )
    return interview
