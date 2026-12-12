from django.db import transaction
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone

from apps.audit.services import record_event
from apps.core.exceptions import InvalidTransition
from apps.employers.models import Company
from apps.notifications.services import notify, notify_officers
from apps.students.models import Skill

from .models import Posting

MIN_REASON_LENGTH = 10
MAX_REASON_LENGTH = 500
SUBSTANTIVE_FIELDS = (
    "title",
    "description",
    "work_mode",
    "stipend",
    "positions",
    "deadline",
)


def _lock(posting_id):
    return (
        Posting.objects.select_for_update(of=("self",))
        .select_related("company")
        .get(pk=posting_id)
    )


def _owned(posting_id, owner):
    posting = _lock(posting_id)
    if posting.company.owner_id != owner.pk:
        raise InvalidTransition("You can only manage your own postings.")
    return posting


def _set_skills(posting, skill_names):
    skills = [Skill.objects.get_or_create(name=n)[0] for n in skill_names]
    posting.required_skills.set(skills)


@transaction.atomic
def create_posting(company, data, skill_names, request=None):
    if company.approval_status != Company.ApprovalStatus.APPROVED:
        raise InvalidTransition(
            "Your company must be approved before creating postings."
        )
    posting = Posting.objects.create(
        company=company, status=Posting.Status.DRAFT, **data
    )
    _set_skills(posting, skill_names)
    record_event(request, "posting_created", actor=company.owner, target=posting)
    return posting


@transaction.atomic
def update_posting(posting_id, owner, data, skill_names, request=None):
    posting = _owned(posting_id, owner)
    if posting.status == Posting.Status.CLOSED:
        raise InvalidTransition("Closed postings cannot be edited.")
    if "positions" in data and data["positions"] != posting.positions:
        from apps.applications.models import Application

        selected = Application.objects.filter(
            posting=posting, status=Application.Status.SELECTED
        ).count()
        if data["positions"] < selected:
            raise InvalidTransition(
                f"{selected} applicants are already selected; positions cannot be fewer."
            )
    old_skills = set(posting.required_skills.values_list("name", flat=True))
    changed = [
        f for f in SUBSTANTIVE_FIELDS if f in data and getattr(posting, f) != data[f]
    ]
    if set(skill_names) != old_skills:
        changed.append("required_skills")
    for field, value in data.items():
        setattr(posting, field, value)
    needs_reapproval = posting.status == Posting.Status.APPROVED and bool(changed)
    if needs_reapproval:
        posting.status = Posting.Status.PENDING_APPROVAL
        posting.reviewed_by = None
        posting.reviewed_at = None
    posting.save()
    _set_skills(posting, skill_names)
    record_event(
        request,
        "posting_updated",
        actor=owner,
        target=posting,
        metadata={"substantive_changes": changed},
    )
    if needs_reapproval:
        record_event(
            request,
            "posting_reapproval_required",
            actor=owner,
            target=posting,
            metadata={"fields": changed},
        )
        notify_officers(
            "posting_pending_review",
            "Posting needs re-approval",
            f"{posting.title} ({posting.company.name})",
            reverse("postings:officer_posting_detail", args=[posting.pk]),
        )
    return posting


@transaction.atomic
def submit_posting(posting_id, owner, request=None):
    posting = _owned(posting_id, owner)
    if posting.status not in (Posting.Status.DRAFT, Posting.Status.REJECTED):
        raise InvalidTransition("Only drafts or rejected postings can be submitted.")
    if posting.deadline <= timezone.now():
        raise InvalidTransition("The deadline must be in the future before submitting.")
    posting.status = Posting.Status.PENDING_APPROVAL
    posting.rejection_reason = ""
    posting.save(update_fields=["status", "rejection_reason", "updated_at"])
    record_event(request, "posting_submitted", actor=owner, target=posting)
    notify_officers(
        "posting_pending_review",
        "Posting awaiting review",
        f"{posting.title} ({posting.company.name})",
        reverse("postings:officer_posting_detail", args=[posting.pk]),
    )
    return posting


@transaction.atomic
def approve_posting(posting_id, officer, request=None):
    posting = _lock(posting_id)
    if posting.status != Posting.Status.PENDING_APPROVAL:
        raise InvalidTransition("Only postings pending approval can be approved.")
    if posting.company.approval_status != Company.ApprovalStatus.APPROVED:
        raise InvalidTransition("The company is no longer approved.")
    if posting.deadline <= timezone.now():
        raise InvalidTransition(
            "The deadline has passed; ask the employer to extend it."
        )
    posting.status = Posting.Status.APPROVED
    posting.reviewed_by = officer
    posting.reviewed_at = timezone.now()
    posting.rejection_reason = ""
    posting.save(
        update_fields=[
            "status",
            "reviewed_by",
            "reviewed_at",
            "rejection_reason",
            "updated_at",
        ]
    )
    record_event(request, "posting_approved", actor=officer, target=posting)
    notify(
        posting.company.owner,
        "posting_approved",
        "Posting approved",
        f"{posting.title} is now visible to students.",
        reverse("postings:employer_posting_detail", args=[posting.pk]),
    )
    return posting


@transaction.atomic
def reject_posting(posting_id, officer, reason, request=None):
    reason = (reason or "").strip()
    if len(reason) < MIN_REASON_LENGTH:
        raise InvalidTransition(
            f"A rejection reason of at least {MIN_REASON_LENGTH} characters is required."
        )
    if len(reason) > MAX_REASON_LENGTH:
        raise InvalidTransition(
            f"The reason must be {MAX_REASON_LENGTH} characters or fewer."
        )
    posting = _lock(posting_id)
    if posting.status != Posting.Status.PENDING_APPROVAL:
        raise InvalidTransition("Only postings pending approval can be rejected.")
    posting.status = Posting.Status.REJECTED
    posting.reviewed_by = officer
    posting.reviewed_at = timezone.now()
    posting.rejection_reason = reason
    posting.save(
        update_fields=[
            "status",
            "reviewed_by",
            "reviewed_at",
            "rejection_reason",
            "updated_at",
        ]
    )
    record_event(
        request,
        "posting_rejected",
        actor=officer,
        target=posting,
        metadata={"reason": reason},
    )
    notify(
        posting.company.owner,
        "posting_rejected",
        "Posting rejected",
        f"{posting.title}: {reason}",
        reverse("postings:employer_posting_detail", args=[posting.pk]),
    )
    return posting


@transaction.atomic
def close_posting(posting_id, owner, request=None):
    posting = _owned(posting_id, owner)
    if posting.status == Posting.Status.CLOSED:
        raise InvalidTransition("This posting is already closed.")
    posting.status = Posting.Status.CLOSED
    posting.save(update_fields=["status", "updated_at"])
    record_event(request, "posting_closed", actor=owner, target=posting)
    return posting


def search_open_postings(q="", location="", work_mode="", skill=""):
    qs = (
        Posting.objects.open()
        .select_related("company")
        .prefetch_related("required_skills")
    )
    if q:
        qs = qs.filter(
            Q(title__icontains=q)
            | Q(description__icontains=q)
            | Q(company__name__icontains=q)
        )
    if location:
        qs = qs.filter(location__icontains=location)
    if work_mode:
        qs = qs.filter(work_mode=work_mode)
    if skill:
        qs = qs.filter(required_skills__name=skill.strip().lower())
    return qs.distinct().order_by("deadline", "pk")
