from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.core.exceptions import InvalidTransition
from apps.employers.models import Company
from apps.postings import services
from apps.postings.models import Posting

pytestmark = pytest.mark.django_db
PW = "Str0ng-pass-123"


def make_user(email, role):
    return User.objects.create_user(
        email=email, password=PW, full_name="Test User", role=role
    )


def make_company(
    email="emp@example.com", name="Acme", status=Company.ApprovalStatus.APPROVED
):
    owner = make_user(email, User.Role.EMPLOYER)
    return Company.objects.create(
        owner=owner,
        name=name,
        industry="Software",
        description="d",
        location="Karachi",
        contact_person="Emp",
        contact_phone="0300-1234567",
        approval_status=status,
    )


def data(**over):
    base = {
        "title": "Backend Intern",
        "description": "Build APIs.",
        "location": "Karachi",
        "work_mode": Posting.WorkMode.HYBRID,
        "duration_weeks": 8,
        "stipend": 30000,
        "positions": 2,
        "deadline": timezone.now() + timedelta(days=10),
    }
    base.update(over)
    return base


def make_posting(company, status=Posting.Status.DRAFT, skills=("python",), **over):
    p = services.create_posting(company, data(**over), list(skills))
    if status != Posting.Status.DRAFT:
        Posting.objects.filter(pk=p.pk).update(status=status)
        p.refresh_from_db()
    return p


@pytest.fixture
def officer():
    return make_user("officer@example.com", User.Role.OFFICER)


def test_create_requires_approved_company():
    c = make_company(status=Company.ApprovalStatus.PENDING)
    with pytest.raises(InvalidTransition):
        services.create_posting(c, data(), [])


def test_create_draft_with_skills_and_audit():
    p = make_posting(make_company(), skills=("python", "sql"))
    assert p.status == Posting.Status.DRAFT
    assert set(p.required_skills.values_list("name", flat=True)) == {"python", "sql"}
    assert AuditLog.objects.filter(action="posting_created").exists()


def test_submit_flow_and_rejects_past_deadline():
    c = make_company()
    p = make_posting(c)
    services.submit_posting(p.pk, c.owner)
    p.refresh_from_db()
    assert p.status == Posting.Status.PENDING_APPROVAL
    with pytest.raises(InvalidTransition):
        services.submit_posting(p.pk, c.owner)  # not a draft any more
    late = make_posting(c, deadline=timezone.now() - timedelta(hours=1))
    with pytest.raises(InvalidTransition):
        services.submit_posting(late.pk, c.owner)


def test_approve_and_reject(officer):
    c = make_company()
    p = make_posting(c, status=Posting.Status.PENDING_APPROVAL)
    services.approve_posting(p.pk, officer)
    p.refresh_from_db()
    assert p.status == Posting.Status.APPROVED and p.reviewed_by == officer
    with pytest.raises(InvalidTransition):
        services.approve_posting(p.pk, officer)
    q = make_posting(c, status=Posting.Status.PENDING_APPROVAL)
    with pytest.raises(InvalidTransition):
        services.reject_posting(q.pk, officer, "short")
    with pytest.raises(InvalidTransition):
        services.reject_posting(q.pk, officer, "x" * 501)
    services.reject_posting(q.pk, officer, "Description is too vague to approve.")
    q.refresh_from_db()
    assert q.status == Posting.Status.REJECTED and q.rejection_reason
    assert AuditLog.objects.filter(action="posting_rejected").exists()


def test_approve_refused_after_deadline(officer):
    c = make_company()
    p = make_posting(c, status=Posting.Status.PENDING_APPROVAL)
    with freeze_time(p.deadline + timedelta(seconds=1)):
        with pytest.raises(InvalidTransition):
            services.approve_posting(p.pk, officer)


def test_substantive_edit_of_approved_requires_reapproval():
    c = make_company()
    p = make_posting(c, status=Posting.Status.APPROVED)
    services.update_posting(p.pk, c.owner, data(title="New Title"), ["python"])
    p.refresh_from_db()
    assert p.status == Posting.Status.PENDING_APPROVAL
    assert AuditLog.objects.filter(action="posting_reapproval_required").exists()


def test_non_substantive_edit_keeps_approved():
    c = make_company()
    p = make_posting(c, status=Posting.Status.APPROVED)
    services.update_posting(
        p.pk,
        c.owner,
        data(deadline=p.deadline, location="Lahore", duration_weeks=12),
        ["python"],
    )
    p.refresh_from_db()
    assert p.status == Posting.Status.APPROVED and p.location == "Lahore"


def test_skill_change_is_substantive():
    c = make_company()
    p = make_posting(c, status=Posting.Status.APPROVED)
    services.update_posting(
        p.pk, c.owner, data(deadline=p.deadline), ["python", "django"]
    )
    p.refresh_from_db()
    assert p.status == Posting.Status.PENDING_APPROVAL


def test_close_and_no_edit_after_close():
    c = make_company()
    p = make_posting(c, status=Posting.Status.PENDING_APPROVAL)
    services.close_posting(p.pk, c.owner)  # owner may close even while pending
    with pytest.raises(InvalidTransition):
        services.update_posting(p.pk, c.owner, data(), [])
    with pytest.raises(InvalidTransition):
        services.close_posting(p.pk, c.owner)


def test_other_employer_cannot_manage():
    c = make_company()
    other = make_company("other@example.com", "Other Ltd")
    p = make_posting(c)
    with pytest.raises(InvalidTransition):
        services.submit_posting(p.pk, other.owner)
    with pytest.raises(InvalidTransition):
        services.close_posting(p.pk, other.owner)


def test_open_deadline_boundary():
    c = make_company()
    p = make_posting(c, status=Posting.Status.APPROVED)

    def is_open():
        # open() reads the clock when the queryset is built, so build it inside the freeze
        return Posting.objects.open().filter(pk=p.pk).exists()

    with freeze_time(p.deadline - timedelta(seconds=1)):
        assert is_open()
    with freeze_time(p.deadline):
        assert not is_open()
    with freeze_time(p.deadline + timedelta(seconds=1)):
        assert not is_open()


def test_search_filters_and_only_open_results():
    c = make_company()
    make_posting(
        c, status=Posting.Status.APPROVED, skills=("python",), title="Python Dev"
    )
    make_posting(
        c,
        status=Posting.Status.APPROVED,
        skills=("java",),
        title="Java Dev",
        work_mode=Posting.WorkMode.REMOTE,
        location="Lahore",
    )
    make_posting(c, status=Posting.Status.DRAFT, title="Hidden Draft")
    make_posting(
        c,
        status=Posting.Status.APPROVED,
        title="Expired Dev",
        deadline=timezone.now() - timedelta(days=1),
    )
    titles = lambda qs: {p.title for p in qs}  # noqa: E731
    assert titles(services.search_open_postings()) == {"Python Dev", "Java Dev"}
    assert titles(services.search_open_postings(q="python")) == {"Python Dev"}
    assert titles(services.search_open_postings(q="acme")) == {
        "Python Dev",
        "Java Dev",
    }
    assert titles(services.search_open_postings(location="lahore")) == {"Java Dev"}
    assert titles(services.search_open_postings(work_mode="REMOTE")) == {"Java Dev"}
    assert titles(services.search_open_postings(skill="Java")) == {"Java Dev"}


# ---------------- views ----------------
def dt_local(dt):
    return timezone.localtime(dt).strftime("%Y-%m-%dT%H:%M")


def test_employer_creates_posting_via_view(client):
    c = make_company()
    client.force_login(c.owner)
    resp = client.post(
        reverse("postings:employer_posting_create"),
        {
            "title": "QA Intern",
            "description": "Test things.",
            "location": "Karachi",
            "work_mode": "ONSITE",
            "duration_weeks": 6,
            "stipend": "",
            "positions": 1,
            "deadline": dt_local(timezone.now() + timedelta(days=5)),
            "skills_text": "selenium, python",
        },
    )
    assert resp.status_code == 302
    p = Posting.objects.get(title="QA Intern")
    assert p.required_skills.count() == 2 and p.stipend is None


def test_past_deadline_rejected_by_form(client):
    c = make_company()
    client.force_login(c.owner)
    resp = client.post(
        reverse("postings:employer_posting_create"),
        {
            "title": "Old",
            "description": "x",
            "location": "K",
            "work_mode": "ONSITE",
            "duration_weeks": 6,
            "positions": 1,
            "deadline": dt_local(timezone.now() - timedelta(days=1)),
            "skills_text": "",
        },
    )
    assert resp.status_code == 200 and not Posting.objects.exists()


def test_unapproved_employer_redirected(client):
    c = make_company(status=Company.ApprovalStatus.PENDING)
    client.force_login(c.owner)
    resp = client.get(reverse("postings:employer_posting_list"))
    assert resp.status_code == 302 and resp.url == reverse("employer_pending")


def test_wrong_roles_get_403(client):
    client.force_login(make_user("s@example.com", User.Role.STUDENT))
    assert client.get(reverse("postings:employer_posting_list")).status_code == 403
    assert client.get(reverse("postings:officer_posting_list")).status_code == 403
    client.force_login(make_user("e@example.com", User.Role.EMPLOYER))
    assert client.get(reverse("postings:browse")).status_code == 403


def test_other_employers_posting_is_404(client):
    c = make_company()
    other = make_company("other@example.com", "Other Ltd")
    p = make_posting(c)
    client.force_login(other.owner)
    assert (
        client.get(reverse("postings:employer_posting_detail", args=[p.pk])).status_code
        == 404
    )
    assert (
        client.post(reverse("postings:employer_posting_close", args=[p.pk])).status_code
        == 404
    )


def test_action_views_are_post_only(client):
    c = make_company()
    p = make_posting(c)
    client.force_login(c.owner)
    assert (
        client.get(reverse("postings:employer_posting_submit", args=[p.pk])).status_code
        == 405
    )


def test_officer_approves_via_view(client, officer):
    c = make_company()
    p = make_posting(c, status=Posting.Status.PENDING_APPROVAL)
    client.force_login(officer)
    resp = client.post(reverse("postings:officer_posting_approve", args=[p.pk]))
    assert resp.status_code == 302
    p.refresh_from_db()
    assert p.status == Posting.Status.APPROVED


def test_student_sees_only_open_postings(client):
    c = make_company()
    open_p = make_posting(c, status=Posting.Status.APPROVED)
    draft = make_posting(c, title="Draft")
    student = make_user("s@example.com", User.Role.STUDENT)
    client.force_login(student)
    assert (
        client.get(reverse("postings:posting_detail", args=[open_p.pk])).status_code
        == 200
    )
    assert (
        client.get(reverse("postings:posting_detail", args=[draft.pk])).status_code
        == 404
    )
    resp = client.get(reverse("postings:browse"), {"q": "backend"})
    assert open_p in list(resp.context["page"])


def edit_payload(**over):
    base = {
        "title": "Changed Title",
        "description": "Build APIs.",
        "location": "Karachi",
        "work_mode": "HYBRID",
        "duration_weeks": 8,
        "stipend": 30000,
        "positions": 2,
        "deadline": dt_local(timezone.now() + timedelta(days=10)),
        "skills_text": "python",
    }
    base.update(over)
    return base


def test_employer_pages_render(client):
    c = make_company()
    p = make_posting(c)
    client.force_login(c.owner)
    for name, args in [
        ("postings:employer_posting_list", []),
        ("postings:employer_posting_create", []),
        ("postings:employer_posting_detail", [p.pk]),
        ("postings:employer_posting_edit", [p.pk]),
    ]:
        assert client.get(reverse(name, args=args)).status_code == 200
    resp = client.get(reverse("postings:employer_posting_list"), {"status": "DRAFT"})
    assert resp.status_code == 200


def test_employer_edit_view_sends_approved_posting_back_for_review(client):
    c = make_company()
    p = make_posting(c, status=Posting.Status.APPROVED)
    client.force_login(c.owner)
    resp = client.post(
        reverse("postings:employer_posting_edit", args=[p.pk]), edit_payload()
    )
    assert resp.status_code == 302
    p.refresh_from_db()
    assert p.title == "Changed Title"
    assert p.status == Posting.Status.PENDING_APPROVAL


def test_employer_submit_and_close_views(client):
    c = make_company()
    p = make_posting(c)
    client.force_login(c.owner)
    client.post(reverse("postings:employer_posting_submit", args=[p.pk]))
    p.refresh_from_db()
    assert p.status == Posting.Status.PENDING_APPROVAL
    client.post(reverse("postings:employer_posting_close", args=[p.pk]))
    p.refresh_from_db()
    assert p.status == Posting.Status.CLOSED


def test_closed_posting_edit_redirects(client):
    c = make_company()
    p = make_posting(c, status=Posting.Status.CLOSED)
    client.force_login(c.owner)
    resp = client.get(reverse("postings:employer_posting_edit", args=[p.pk]))
    assert resp.status_code == 302


def test_officer_review_pages_and_reject_view(client, officer):
    c = make_company()
    p = make_posting(c, status=Posting.Status.PENDING_APPROVAL)
    client.force_login(officer)
    assert client.get(reverse("postings:officer_posting_list")).status_code == 200
    assert (
        client.get(
            reverse("postings:officer_posting_list"), {"status": "APPROVED"}
        ).status_code
        == 200
    )
    assert (
        client.get(reverse("postings:officer_posting_detail", args=[p.pk])).status_code
        == 200
    )
    url = reverse("postings:officer_posting_reject", args=[p.pk])
    client.post(url, {"reason": "short"})  # too short: nothing changes
    p.refresh_from_db()
    assert p.status == Posting.Status.PENDING_APPROVAL
    client.post(url, {"reason": "Description is too vague to approve."})
    p.refresh_from_db()
    assert p.status == Posting.Status.REJECTED


def test_browse_filters_via_view(client):
    c = make_company()
    make_posting(
        c, status=Posting.Status.APPROVED, title="Remote Python", work_mode="REMOTE"
    )
    client.force_login(make_user("s@example.com", User.Role.STUDENT))
    resp = client.get(
        reverse("postings:browse"), {"work_mode": "REMOTE", "skill": "python"}
    )
    assert resp.status_code == 200
    assert len(resp.context["page"]) == 1
