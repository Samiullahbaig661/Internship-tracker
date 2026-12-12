import pytest
from django.http import HttpResponse
from django.test import RequestFactory
from django.urls import reverse

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.core.exceptions import InvalidTransition
from apps.employers import services
from apps.employers.models import Company
from apps.employers.permissions import require_approved_company

pytestmark = pytest.mark.django_db
PW = "Str0ng-pass-123"


def make_user(email, role, name="Test User"):
    return User.objects.create_user(email=email, password=PW, full_name=name, role=role)


def make_company(owner=None, status=Company.ApprovalStatus.PENDING):
    owner = owner or make_user("emp@example.com", User.Role.EMPLOYER)
    return Company.objects.create(
        owner=owner,
        name="Acme",
        industry="Software",
        website="https://acme.example",
        description="Builds things",
        location="Karachi",
        contact_person="Ali",
        contact_phone="0300-1234567",
        approval_status=status,
    )


@pytest.fixture
def officer():
    return make_user("officer@example.com", User.Role.OFFICER)


def test_approve_pending_company(officer):
    c = make_company()
    services.approve_company(c.pk, officer)
    c.refresh_from_db()
    assert c.approval_status == Company.ApprovalStatus.APPROVED
    assert c.reviewed_by == officer and c.reviewed_at
    assert AuditLog.objects.filter(action="company_approved").exists()


def test_approve_non_pending_raises(officer):
    c = make_company(status=Company.ApprovalStatus.APPROVED)
    with pytest.raises(InvalidTransition):
        services.approve_company(c.pk, officer)


def test_reject_requires_reason(officer):
    c = make_company()
    with pytest.raises(InvalidTransition):
        services.reject_company(c.pk, officer, "short")
    services.reject_company(c.pk, officer, "Incomplete company details provided.")
    c.refresh_from_db()
    assert c.approval_status == Company.ApprovalStatus.REJECTED
    assert "Incomplete" in c.rejection_reason
    assert AuditLog.objects.filter(action="company_rejected").exists()


def test_reject_reason_too_long(officer):
    c = make_company()
    with pytest.raises(InvalidTransition):
        services.reject_company(c.pk, officer, "x" * 501)


def test_resubmit_only_from_rejected_and_by_owner(officer):
    c = make_company(status=Company.ApprovalStatus.REJECTED)
    data = {
        "name": "Acme 2",
        "industry": "Software",
        "website": "",
        "description": "x",
        "location": "Karachi",
        "contact_person": "Ali",
        "contact_phone": "0300-1234567",
    }
    stranger = make_user("other@example.com", User.Role.EMPLOYER)
    with pytest.raises(InvalidTransition):
        services.resubmit_company(c.pk, stranger, data)
    services.resubmit_company(c.pk, c.owner, data)
    c.refresh_from_db()
    assert c.approval_status == Company.ApprovalStatus.PENDING
    assert c.rejection_reason == "" and c.reviewed_by is None
    with pytest.raises(InvalidTransition):
        services.resubmit_company(c.pk, c.owner, data)


def test_officer_views_require_officer_role(client):
    c = make_company()
    employer = c.owner
    client.force_login(employer)
    resp = client.post(reverse("employers:officer_company_approve", args=[c.pk]))
    assert resp.status_code == 403
    c.refresh_from_db()
    assert c.approval_status == Company.ApprovalStatus.PENDING
    assert AuditLog.objects.filter(action="unauthorized_access_attempt").exists()


def test_officer_can_approve_via_view(client, officer):
    c = make_company()
    client.force_login(officer)
    resp = client.post(reverse("employers:officer_company_approve", args=[c.pk]))
    assert resp.status_code == 302
    c.refresh_from_db()
    assert c.approval_status == Company.ApprovalStatus.APPROVED


def test_approve_is_post_only(client, officer):
    c = make_company()
    client.force_login(officer)
    assert (
        client.get(
            reverse("employers:officer_company_approve", args=[c.pk])
        ).status_code
        == 405
    )


def test_list_filters_by_status(client, officer):
    make_company()
    client.force_login(officer)
    resp = client.get(reverse("employers:officer_company_list"), {"status": "APPROVED"})
    assert resp.status_code == 200
    assert len(resp.context["page"]) == 0


def test_company_edit_blocked_unless_rejected(client):
    c = make_company()
    client.force_login(c.owner)
    resp = client.get(reverse("employers:company_edit"))
    assert resp.status_code == 302


def test_home_url_for_each_role(officer):
    from apps.accounts.services import home_url_for

    pending = make_company()
    assert home_url_for(pending.owner) == reverse("employer_pending")
    pending.approval_status = Company.ApprovalStatus.APPROVED
    pending.save()
    pending.owner.refresh_from_db()
    assert home_url_for(pending.owner) == reverse("employer_dashboard")
    assert home_url_for(officer) == reverse("officer_dashboard")


def test_require_approved_company_decorator():
    @require_approved_company
    def protected(request):
        return HttpResponse("ok")

    factory = RequestFactory()
    pending = make_company()
    req = factory.get("/employer/postings/")
    req.user = pending.owner
    resp = protected(req)
    assert resp.status_code == 302
    assert resp["Location"] == reverse("employer_pending")

    pending.approval_status = Company.ApprovalStatus.APPROVED
    pending.save()
    pending.owner.refresh_from_db()
    req.user = pending.owner
    ok_resp = protected(req)
    assert ok_resp.status_code == 200
    assert ok_resp.content == b"ok"


# ---------------- officer views ----------------
def test_officer_company_list_and_detail_render(client, officer):
    c = make_company()
    client.force_login(officer)
    assert client.get(reverse("employers:officer_company_list")).status_code == 200
    assert (
        client.get(
            reverse("employers:officer_company_list"), {"status": "APPROVED"}
        ).status_code
        == 200
    )
    assert (
        client.get(reverse("employers:officer_company_detail", args=[c.pk])).status_code
        == 200
    )


def test_officer_reject_view_validates_reason(client, officer):
    c = make_company()
    client.force_login(officer)
    url = reverse("employers:officer_company_reject", args=[c.pk])
    client.post(url, {"reason": "short"})
    c.refresh_from_db()
    assert c.approval_status == Company.ApprovalStatus.PENDING
    client.post(url, {"reason": "Incomplete company details provided."})
    c.refresh_from_db()
    assert c.approval_status == Company.ApprovalStatus.REJECTED


# ---------------- company_edit ----------------
def test_rejected_employer_can_edit_and_resubmit(client):
    c = make_company(status=Company.ApprovalStatus.REJECTED)
    client.force_login(c.owner)
    assert client.get(reverse("employers:company_edit")).status_code == 200
    resp = client.post(
        reverse("employers:company_edit"),
        {
            "name": "Acme Resubmitted",
            "industry": "Software",
            "website": "https://acme.example",
            "description": "Builds things, now with more detail.",
            "location": "Lahore",
            "contact_person": "Ali",
            "contact_phone": "0300-7654321",
        },
    )
    assert resp.status_code == 302
    c.refresh_from_db()
    assert c.approval_status == Company.ApprovalStatus.PENDING
    assert c.name == "Acme Resubmitted"


def test_pending_employer_is_redirected_from_company_edit(client):
    c = make_company(status=Company.ApprovalStatus.PENDING)
    client.force_login(c.owner)
    resp = client.get(reverse("employers:company_edit"))
    assert resp.status_code == 302
    assert resp.url == reverse("employer_pending")
