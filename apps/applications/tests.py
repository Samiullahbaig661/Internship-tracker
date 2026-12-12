import itertools
import threading
from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import connection
from django.db.models import ProtectedError
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.applications import services
from apps.applications.models import Application, Interview
from apps.audit.models import AuditLog
from apps.core.exceptions import (
    CapacityExceeded,
    DuplicateApplication,
    InvalidTransition,
)
from apps.employers.models import Company
from apps.postings import services as posting_services
from apps.postings.models import Posting
from apps.students.models import CVVersion, Skill, StudentProfile

pytestmark = pytest.mark.django_db
PW = "Str0ng-pass-123"
S = Application.Status
_counter = itertools.count(1)


@pytest.fixture(autouse=True)
def private_media(settings, tmp_path):
    settings.PRIVATE_MEDIA_ROOT = tmp_path


def make_user(email, role):
    return User.objects.create_user(
        email=email, password=PW, full_name="Test User", role=role
    )


def make_company(name=None):
    n = next(_counter)
    owner = make_user(f"emp{n}@example.com", User.Role.EMPLOYER)
    return Company.objects.create(
        owner=owner,
        name=name or f"Acme {n}",
        industry="Software",
        description="d",
        location="Karachi",
        contact_person="Emp",
        contact_phone="0300-1234567",
        approval_status=Company.ApprovalStatus.APPROVED,
    )


def make_posting(company, positions=2, status=Posting.Status.APPROVED, deadline=None):
    return Posting.objects.create(
        company=company,
        title="Backend Intern",
        description="Build APIs.",
        location="Karachi",
        work_mode=Posting.WorkMode.HYBRID,
        duration_weeks=8,
        positions=positions,
        deadline=deadline or timezone.now() + timedelta(days=10),
        status=status,
    )


def make_ready_student():
    n = next(_counter)
    user = make_user(f"stu{n}@example.com", User.Role.STUDENT)
    profile = StudentProfile.objects.create(
        user=user,
        student_id=f"23-{n:06d}-001",
        phone="0300-1234567",
        degree_program="BSE",
        semester=5,
    )
    profile.skills.add(Skill.objects.get_or_create(name="python")[0])
    cv = CVVersion(
        profile=profile,
        version_number=1,
        original_filename="cv.pdf",
        size_bytes=10,
        sha256="a" * 64,
    )
    cv.file.save("cv.pdf", ContentFile(b"%PDF-1.4\n0"), save=False)
    cv.save()
    return profile


def make_application(posting, profile=None, status=S.SUBMITTED):
    profile = profile or make_ready_student()
    app = services.apply(profile.user, posting.pk)
    if status != S.SUBMITTED:
        Application.objects.filter(pk=app.pk).update(status=status)
        app.refresh_from_db()
    return app


def future(days=2):
    return timezone.now() + timedelta(days=days)


def interview_data(**over):
    base = {
        "scheduled_at": future(),
        "mode": Interview.Mode.ONLINE,
        "location_or_link": "https://meet.example/abc",
        "notes": "",
    }
    base.update(over)
    return base


def dt_local(dt):
    return timezone.localtime(dt).strftime("%Y-%m-%dT%H:%M")


# ---------------- apply ----------------
def test_apply_creates_snapshot_history_and_audit():
    c = make_company()
    posting = make_posting(c)
    profile = make_ready_student()
    app = services.apply(profile.user, posting.pk, "  I love this  ")
    assert app.status == S.SUBMITTED and app.cover_note == "I love this"
    snap = app.snapshot
    assert snap["student_id"] == profile.student_id
    assert snap["skills"] == ["python"] and snap["cgpa"] is None
    assert snap["cv"]["version_number"] == 1
    assert app.history.count() == 1
    assert AuditLog.objects.filter(action="application_submitted").exists()


def test_apply_requires_complete_profile():
    posting = make_posting(make_company())
    user = make_user("incomplete@example.com", User.Role.STUDENT)
    StudentProfile.objects.create(user=user, student_id="23-999999-001")
    with pytest.raises(InvalidTransition, match="Complete your profile"):
        services.apply(user, posting.pk)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"status": Posting.Status.DRAFT},
        {"status": Posting.Status.PENDING_APPROVAL},
        {"status": Posting.Status.CLOSED},
        {"deadline": timezone.now() - timedelta(hours=1)},
    ],
)
def test_apply_requires_open_posting(kwargs):
    posting = make_posting(make_company(), **kwargs)
    with pytest.raises(InvalidTransition, match="not open"):
        services.apply(make_ready_student().user, posting.pk)


def test_duplicate_application_refused_even_after_withdrawal():
    posting = make_posting(make_company())
    profile = make_ready_student()
    app = services.apply(profile.user, posting.pk)
    with pytest.raises(DuplicateApplication):
        services.apply(profile.user, posting.pk)
    services.withdraw(app.pk, profile.user)
    with pytest.raises(DuplicateApplication, match="cannot reapply"):
        services.apply(profile.user, posting.pk)


# ---------------- immutability ----------------
def test_snapshot_is_frozen_after_profile_changes():
    posting = make_posting(make_company())
    profile = make_ready_student()
    app = services.apply(profile.user, posting.pk)
    profile.degree_program = "MBA"
    profile.save()
    profile.skills.clear()
    app.refresh_from_db()
    assert app.snapshot["degree_program"] == "BSE"
    assert app.snapshot["skills"] == ["python"]


def test_application_rejects_edits_to_submitted_data():
    posting = make_posting(make_company())
    profile = make_ready_student()
    app = services.apply(profile.user, posting.pk)
    app.snapshot = {"hacked": True}
    with pytest.raises(ValidationError):
        app.save()
    app.refresh_from_db()
    app.cover_note = "changed"
    with pytest.raises(ValidationError):
        app.save()
    app.refresh_from_db()
    other_cv = CVVersion.objects.create(
        profile=profile,
        version_number=2,
        file="cv/x/v2.pdf",
        original_filename="n.pdf",
        size_bytes=1,
        sha256="b" * 64,
    )
    app.cv_version = other_cv
    with pytest.raises(ValidationError):
        app.save()
    app.refresh_from_db()
    app.status = S.UNDER_REVIEW  # status changes remain allowed
    app.save()


def test_cv_used_by_application_cannot_be_deleted():
    app = make_application(make_posting(make_company()))
    with pytest.raises(ProtectedError):
        app.cv_version.delete()


def test_history_is_append_only():
    app = make_application(make_posting(make_company()))
    entry = app.history.first()
    entry.note = "x"
    with pytest.raises(ValidationError):
        entry.save()
    with pytest.raises(ValidationError):
        entry.delete()


# ---------------- transitions ----------------
@pytest.mark.parametrize("current", list(S))
@pytest.mark.parametrize("target", services.EMPLOYER_ACTIONS)
def test_employer_transition_matrix(current, target):
    c = make_company()
    app = make_application(make_posting(c, positions=5), status=current)
    if target in services.ALLOWED.get(current, set()):
        services.change_status(app.pk, target, c.owner)
        app.refresh_from_db()
        assert app.status == target
        assert app.history.last().to_status == target
    else:
        with pytest.raises(InvalidTransition):
            services.change_status(app.pk, target, c.owner)


def test_interview_status_cannot_be_set_directly():
    c = make_company()
    app = make_application(make_posting(c), status=S.SHORTLISTED)
    with pytest.raises(InvalidTransition):
        services.change_status(app.pk, S.INTERVIEW_SCHEDULED, c.owner)


@pytest.mark.parametrize("current", list(S))
def test_withdraw_matrix(current):
    app = make_application(make_posting(make_company()), status=current)
    if services.can_withdraw(app):
        services.withdraw(app.pk, app.student.user)
        app.refresh_from_db()
        assert app.status == S.WITHDRAWN
    else:
        with pytest.raises(InvalidTransition):
            services.withdraw(app.pk, app.student.user)


def test_only_owner_employer_and_owner_student_can_act():
    c = make_company()
    other_company = make_company()
    app = make_application(make_posting(c))
    with pytest.raises(InvalidTransition):
        services.change_status(app.pk, S.UNDER_REVIEW, other_company.owner)
    with pytest.raises(InvalidTransition):
        services.change_status(app.pk, S.UNDER_REVIEW, app.student.user)
    with pytest.raises(InvalidTransition):
        services.withdraw(app.pk, make_ready_student().user)


# ---------------- selection capacity ----------------
def test_selection_capacity_and_auto_close():
    c = make_company()
    posting = make_posting(c, positions=2)
    apps_ = [make_application(posting, status=S.SHORTLISTED) for _ in range(3)]
    services.change_status(apps_[0].pk, S.SELECTED, c.owner)
    posting.refresh_from_db()
    assert posting.status == Posting.Status.APPROVED
    services.change_status(apps_[1].pk, S.SELECTED, c.owner)
    posting.refresh_from_db()
    assert posting.status == Posting.Status.CLOSED
    assert AuditLog.objects.filter(action="posting_auto_closed").exists()
    with pytest.raises(CapacityExceeded):
        services.change_status(apps_[2].pk, S.SELECTED, c.owner)
    apps_[2].refresh_from_db()
    assert apps_[2].status == S.SHORTLISTED


def test_selected_is_terminal():
    c = make_company()
    app = make_application(make_posting(c), status=S.SHORTLISTED)
    services.change_status(app.pk, S.SELECTED, c.owner)
    with pytest.raises(InvalidTransition):
        services.withdraw(app.pk, app.student.user)
    with pytest.raises(InvalidTransition):
        services.change_status(app.pk, S.REJECTED, c.owner)


def test_positions_cannot_drop_below_selected_count():
    c = make_company()
    posting = make_posting(c, positions=3)
    for _ in range(2):
        app = make_application(posting, status=S.SHORTLISTED)
        services.change_status(app.pk, S.SELECTED, c.owner)
    payload = {
        "title": posting.title,
        "description": posting.description,
        "location": posting.location,
        "work_mode": posting.work_mode,
        "duration_weeks": posting.duration_weeks,
        "stipend": posting.stipend,
        "positions": 1,
        "deadline": posting.deadline,
    }
    with pytest.raises(InvalidTransition, match="already selected"):
        posting_services.update_posting(posting.pk, c.owner, payload, ["python"])


# ---------------- interviews ----------------
def test_schedule_and_reschedule_interview():
    c = make_company()
    app = make_application(make_posting(c), status=S.SHORTLISTED)
    services.schedule_interview(app.pk, c.owner, interview_data())
    app.refresh_from_db()
    assert app.status == S.INTERVIEW_SCHEDULED and app.interviews.count() == 1
    services.schedule_interview(
        app.pk,
        c.owner,
        interview_data(mode=Interview.Mode.ONSITE, location_or_link="Room 4"),
    )
    app.refresh_from_db()
    assert app.status == S.INTERVIEW_SCHEDULED and app.interviews.count() == 2
    assert app.interviews.first().location_or_link == "Room 4"
    assert app.history.filter(to_status=S.INTERVIEW_SCHEDULED).count() == 1


def test_schedule_rejects_past_time_and_wrong_state():
    c = make_company()
    submitted = make_application(make_posting(c))
    with pytest.raises(InvalidTransition):
        services.schedule_interview(submitted.pk, c.owner, interview_data())
    shortlisted = make_application(make_posting(c), status=S.SHORTLISTED)
    with pytest.raises(InvalidTransition):
        services.schedule_interview(
            shortlisted.pk,
            c.owner,
            interview_data(scheduled_at=timezone.now() - timedelta(hours=1)),
        )


# ---------------- CV access ----------------
def test_employer_cv_access_requires_live_application(client):
    c = make_company()
    app = make_application(make_posting(c))
    url = reverse("cv_download", args=[app.cv_version_id])
    client.force_login(c.owner)
    assert client.get(url).status_code == 200
    client.force_login(make_company().owner)
    assert client.get(url).status_code == 404
    services.withdraw(app.pk, app.student.user)
    client.force_login(c.owner)
    assert client.get(url).status_code == 404


# ---------------- views ----------------
def test_student_apply_view_and_pages(client):
    c = make_company()
    posting = make_posting(c)
    profile = make_ready_student()
    client.force_login(profile.user)
    detail = client.get(reverse("postings:posting_detail", args=[posting.pk]))
    assert detail.status_code == 200 and detail.context["missing"] == []
    assert (
        client.get(reverse("applications:apply", args=[posting.pk])).status_code == 405
    )
    resp = client.post(
        reverse("applications:apply", args=[posting.pk]), {"cover_note": "Hi"}
    )
    app = Application.objects.get()
    assert resp.status_code == 302 and resp.url == reverse(
        "applications:student_application_detail", args=[app.pk]
    )
    assert (
        client.get(reverse("applications:student_application_list")).status_code == 200
    )
    assert (
        client.get(
            reverse("applications:student_application_list"), {"status": "SUBMITTED"}
        ).status_code
        == 200
    )
    assert (
        client.get(
            reverse("applications:student_application_detail", args=[app.pk])
        ).status_code
        == 200
    )
    again = client.post(reverse("applications:apply", args=[posting.pk]))
    assert again.status_code == 302 and Application.objects.count() == 1


def test_student_cannot_see_other_students_application(client):
    app = make_application(make_posting(make_company()))
    client.force_login(make_ready_student().user)
    url = reverse("applications:student_application_detail", args=[app.pk])
    assert client.get(url).status_code == 404
    withdraw = reverse("applications:student_application_withdraw", args=[app.pk])
    assert client.post(withdraw).status_code == 404


def test_student_withdraw_view(client):
    app = make_application(make_posting(make_company()))
    client.force_login(app.student.user)
    client.post(reverse("applications:student_application_withdraw", args=[app.pk]))
    app.refresh_from_db()
    assert app.status == S.WITHDRAWN


def test_role_checks_on_application_views(client):
    c = make_company()
    posting = make_posting(c)
    app = make_application(posting)
    client.force_login(c.owner)
    assert (
        client.post(reverse("applications:apply", args=[posting.pk])).status_code == 403
    )
    client.force_login(app.student.user)
    url = reverse("applications:employer_posting_applications", args=[posting.pk])
    assert client.get(url).status_code == 403


def test_employer_pages_and_actions(client):
    c = make_company()
    posting = make_posting(c)
    app = make_application(posting)
    client.force_login(c.owner)
    listing = client.get(
        reverse("applications:employer_posting_applications", args=[posting.pk])
    )
    assert listing.status_code == 200 and listing.context["filled"] == 0
    assert (
        client.get(
            reverse("applications:employer_posting_applications", args=[posting.pk]),
            {"status": "SUBMITTED"},
        ).status_code
        == 200
    )
    detail = client.get(
        reverse("applications:employer_application_detail", args=[app.pk])
    )
    assert detail.status_code == 200 and b"Test User" in detail.content
    status_url = reverse("applications:employer_application_status", args=[app.pk])
    client.post(status_url, {"to_status": "BOGUS"})
    app.refresh_from_db()
    assert app.status == S.SUBMITTED
    client.post(status_url, {"to_status": "UNDER_REVIEW", "note": "looks good"})
    app.refresh_from_db()
    assert app.status == S.UNDER_REVIEW


def test_employer_interview_view(client):
    c = make_company()
    app = make_application(make_posting(c), status=S.SHORTLISTED)
    client.force_login(c.owner)
    url = reverse("applications:employer_application_interview", args=[app.pk])
    client.post(
        url,
        {
            "scheduled_at": dt_local(timezone.now() - timedelta(days=1)),
            "mode": "ONLINE",
            "location_or_link": "x",
        },
    )
    assert app.interviews.count() == 0
    client.post(
        url,
        {
            "scheduled_at": dt_local(future()),
            "mode": "ONLINE",
            "location_or_link": "https://meet.example/abc",
        },
    )
    app.refresh_from_db()
    assert app.status == S.INTERVIEW_SCHEDULED and app.interviews.count() == 1


def test_other_employer_gets_404(client):
    app = make_application(make_posting(make_company()))
    client.force_login(make_company().owner)
    assert (
        client.get(
            reverse("applications:employer_application_detail", args=[app.pk])
        ).status_code
        == 404
    )
    assert (
        client.post(
            reverse("applications:employer_application_status", args=[app.pk]),
            {"to_status": "UNDER_REVIEW"},
        ).status_code
        == 404
    )


# ---------------- concurrency (needs real PostgreSQL row locks) ----------------
def run_concurrently(fn, args_list):
    results = []
    barrier = threading.Barrier(len(args_list))

    def worker(arg):
        try:
            barrier.wait(timeout=10)
            fn(arg)
            results.append("ok")
        except CapacityExceeded:
            results.append("full")
        except DuplicateApplication:
            results.append("duplicate")
        except Exception as exc:  # noqa: BLE001
            results.append(f"error: {exc!r}")
        finally:
            connection.close()

    threads = [threading.Thread(target=worker, args=(a,)) for a in args_list]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    return results


@pytest.mark.django_db(transaction=True)
def test_concurrent_selection_never_exceeds_positions():
    c = make_company()
    posting = make_posting(c, positions=2)
    ids = [make_application(posting, status=S.SHORTLISTED).pk for _ in range(6)]
    results = run_concurrently(
        lambda app_id: services.change_status(app_id, S.SELECTED, c.owner), ids
    )
    assert results.count("ok") == 2, results
    assert results.count("full") == 4, results
    assert Application.objects.filter(posting=posting, status=S.SELECTED).count() == 2
    posting.refresh_from_db()
    assert posting.status == Posting.Status.CLOSED


@pytest.mark.django_db(transaction=True)
def test_concurrent_duplicate_apply_creates_one_application():
    posting = make_posting(make_company())
    profile = make_ready_student()
    results = run_concurrently(
        lambda _: services.apply(profile.user, posting.pk), range(4)
    )
    assert results.count("ok") == 1, results
    assert results.count("duplicate") == 3, results
    assert Application.objects.filter(student=profile, posting=posting).count() == 1
