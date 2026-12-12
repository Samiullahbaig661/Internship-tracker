from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from apps.audit.services import record_event
from apps.core.exceptions import InvalidTransition
from apps.notifications.services import notify, notify_officers

from .models import Company

MIN_REASON_LENGTH = 10
MAX_REASON_LENGTH = 500


def _locked(company_id):
    return Company.objects.select_for_update().get(pk=company_id)


@transaction.atomic
def approve_company(company_id, officer, request=None):
    company = _locked(company_id)
    if company.approval_status != Company.ApprovalStatus.PENDING:
        raise InvalidTransition("Only pending companies can be approved.")
    company.approval_status = Company.ApprovalStatus.APPROVED
    company.reviewed_by = officer
    company.reviewed_at = timezone.now()
    company.rejection_reason = ""
    company.save(
        update_fields=[
            "approval_status",
            "reviewed_by",
            "reviewed_at",
            "rejection_reason",
        ]
    )
    record_event(request, "company_approved", actor=officer, target=company)
    notify(
        company.owner,
        "company_approved",
        "Company approved",
        f"{company.name} was approved. You can now create postings.",
        reverse("employer_dashboard"),
    )
    return company


@transaction.atomic
def reject_company(company_id, officer, reason, request=None):
    reason = (reason or "").strip()
    if len(reason) < MIN_REASON_LENGTH:
        raise InvalidTransition(
            f"A rejection reason of at least {MIN_REASON_LENGTH} characters is required."
        )
    if len(reason) > MAX_REASON_LENGTH:
        raise InvalidTransition(
            f"The reason must be {MAX_REASON_LENGTH} characters or fewer."
        )
    company = _locked(company_id)
    if company.approval_status != Company.ApprovalStatus.PENDING:
        raise InvalidTransition("Only pending companies can be rejected.")
    company.approval_status = Company.ApprovalStatus.REJECTED
    company.reviewed_by = officer
    company.reviewed_at = timezone.now()
    company.rejection_reason = reason
    company.save(
        update_fields=[
            "approval_status",
            "reviewed_by",
            "reviewed_at",
            "rejection_reason",
        ]
    )
    record_event(
        request,
        "company_rejected",
        actor=officer,
        target=company,
        metadata={"reason": reason},
    )
    notify(
        company.owner,
        "company_rejected",
        "Company registration rejected",
        f"Reason: {reason}",
        reverse("employer_pending"),
    )
    return company


@transaction.atomic
def resubmit_company(company_id, owner, cleaned_data, request=None):
    company = _locked(company_id)
    if company.owner_id != owner.pk:
        raise InvalidTransition("You can only resubmit your own company.")
    if company.approval_status != Company.ApprovalStatus.REJECTED:
        raise InvalidTransition(
            "Only rejected companies can be edited and resubmitted."
        )
    for field, value in cleaned_data.items():
        setattr(company, field, value)
    company.approval_status = Company.ApprovalStatus.PENDING
    company.reviewed_by = None
    company.reviewed_at = None
    company.rejection_reason = ""
    company.save()
    record_event(request, "company_resubmitted", actor=owner, target=company)
    notify_officers(
        "company_pending_review",
        "Company resubmitted",
        f"{company.name} is awaiting review again.",
        reverse("employers:officer_company_detail", args=[company.pk]),
    )
    return company
