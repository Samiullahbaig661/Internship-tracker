from datetime import timedelta

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.applications import services as app_services
from apps.applications.models import Application, Interview
from apps.applications.tests import (
    interview_data,
    make_application,
    make_company,
    make_posting,
    make_ready_student,
    make_user,
)
from apps.dashboards import services
from apps.employers.models import Company
from apps.postings.models import Posting
from apps.students.models import Skill

pytestmark = pytest.mark.django_db
S = Application.Status


@pytest.fixture(autouse=True)
def private_media(settings, tmp_path):
    settings.PRIVATE_MEDIA_ROOT = tmp_path


def count_queries(client, url):
    with CaptureQueriesContext(connection) as ctx:
        assert client.get(url).status_code == 200
    return len(ctx)


# ---------------- access ----------------
def test_dashboards_are_role_scoped(client):
    assert client.get(reverse("student_dashboard")).status_code == 302  # anonymous
    client.force_login(make_ready_student().user)
    assert client.get(reverse("student_dashboard")).status_code == 200
    assert client.get(reverse("employer_dashboard")).status_code == 403
    assert client.get(reverse("officer_dashboard")).status_code == 403
    assert client.get(reverse("placement_summary")).status_code == 403


def test_unapproved_employer_is_sent_to_pending_page(client):
    c = make_company()
    Company.objects.filter(pk=c.pk).update(
        approval_status=Company.ApprovalStatus.PENDING
    )
    client.force_login(c.owner)
    resp = client.get(reverse("employer_dashboard"))
    assert resp.status_code == 302 and resp.url == reverse("employer_pending")


# ---------------- student ----------------
def test_student_dashboard_counts_recent_and_missing_items(client):
    c = make_company()
    p1, p2 = make_posting(c), make_posting(c)
    profile = make_ready_student()
    app_services.apply(profile.user, p1.pk)
    a2 = app_services.apply(profile.user, p2.pk)
    Application.objects.filter(pk=a2.pk).update(status=S.SHORTLISTED)
    client.force_login(profile.user)
    resp = client.get(reverse("student_dashboard"))
    rows = {v: n for v, _label, n in resp.context["status_rows"]}
    assert rows["SUBMITTED"] == 1 and rows["SHORTLISTED"] == 1 and rows["REJECTED"] == 0
    assert len(resp.context["recent"]) == 2 and resp.context["missing"] == []


def test_student_without_profile_still_renders(client):
    client.force_login(make_user("noprofile@example.com", User.Role.STUDENT))
    resp = client.get(reverse("student_dashboard"))
    assert resp.status_code == 200 and resp.context["profile"] is None


def test_upcoming_interviews_use_latest_and_skip_past():
    c = make_company()
    app = make_application(make_posting(c), status=S.SHORTLISTED)
    app_services.schedule_interview(app.pk, c.owner, interview_data())
    later = timezone.now() + timedelta(days=5)
    app_services.schedule_interview(app.pk, c.owner, interview_data(scheduled_at=later))
    upcoming = services.student_dashboard(app.student.user)["upcoming"]
    assert len(upcoming) == 1 and upcoming[0].scheduled_at == later
    Interview.objects.filter(application=app).update(
        scheduled_at=timezone.now() - timedelta(days=1)
    )
    assert services.student_dashboard(app.student.user)["upcoming"] == []


def test_recommended_postings_match_skills_and_exclude_applied():
    c = make_company()
    python = Skill.objects.get_or_create(name="python")[0]
    matching, applied, unrelated = make_posting(c), make_posting(c), make_posting(c)
    matching.required_skills.add(python)
    applied.required_skills.add(python)
    profile = make_ready_student()  # has the "python" skill
    app_services.apply(profile.user, applied.pk)
    rec = services.student_dashboard(profile.user)["recommended"]
    assert [p.pk for p in rec] == [matching.pk] and rec[0].matches == 1
    assert unrelated.pk not in [p.pk for p in rec]


# ---------------- employer ----------------
def test_employer_dashboard_rows_and_awaiting_review(client):
    c = make_company()
    posting = make_posting(c, positions=2)
    make_application(posting)  # SUBMITTED
    chosen = make_application(posting, status=S.SHORTLISTED)
    app_services.change_status(chosen.pk, S.SELECTED, c.owner)
    client.force_login(c.owner)
    resp = client.get(reverse("employer_dashboard"))
    row = resp.context["postings"][0]
    assert (row.applicants, row.new_applicants, row.selected) == (2, 1, 1)
    assert resp.context["awaiting_review"] == 1


def test_employer_dashboard_ignores_other_companies(client):
    mine, other = make_company(), make_company()
    make_application(make_posting(other))
    client.force_login(mine.owner)
    resp = client.get(reverse("employer_dashboard"))
    assert resp.context["postings"] == [] and resp.context["awaiting_review"] == 0


# ---------------- officer ----------------
def test_officer_dashboard_and_placement_totals(client):
    officer = make_user("off@example.com", User.Role.OFFICER)
    c = make_company()
    pending_company = make_company()
    Company.objects.filter(pk=pending_company.pk).update(
        approval_status=Company.ApprovalStatus.PENDING
    )
    live = make_posting(c, positions=2)
    make_posting(c, positions=3, status=Posting.Status.PENDING_APPROVAL)  # excluded
    picked = make_application(live, status=S.SHORTLISTED)
    app_services.change_status(picked.pk, S.SELECTED, c.owner)
    client.force_login(officer)
    resp = client.get(reverse("officer_dashboard"))
    assert resp.context["pending_companies"] == 1
    assert resp.context["pending_postings"] == 1
    totals = resp.context["totals"]
    assert (totals["positions"], totals["selected"]) == (2, 1)
    assert totals["fill_rate"] == 50 and totals["placed_students"] == 1


def test_fill_rate_is_zero_with_no_postings():
    assert services.placement_totals()["fill_rate"] == 0


def test_placement_summary_filters_and_paginates(client):
    officer = make_user("off@example.com", User.Role.OFFICER)
    c = make_company(name="Zeta Labs")
    for _ in range(16):
        make_posting(c)
    make_posting(make_company(name="Other Ltd"), status=Posting.Status.CLOSED)
    client.force_login(officer)
    url = reverse("placement_summary")
    assert len(client.get(url).context["page"]) == 15
    assert client.get(url, {"page": 2}).status_code == 200
    assert len(client.get(url, {"q": "zeta", "page": 2}).context["page"]) == 1
    closed = client.get(url, {"status": "CLOSED"}).context["page"]
    assert [p.company.name for p in closed] == ["Other Ltd"]


# ---------------- query counts must not grow with data ----------------
def test_student_dashboard_query_count_is_constant(client):
    c = make_company()
    profile = make_ready_student()
    app_services.apply(profile.user, make_posting(c).pk)
    client.force_login(profile.user)
    url = reverse("student_dashboard")
    client.get(url)  # warm up
    small = count_queries(client, url)
    python = Skill.objects.get_or_create(name="python")[0]
    for _ in range(8):
        posting = make_posting(c)
        posting.required_skills.add(python)
        app_services.apply(profile.user, make_posting(c).pk)
    assert count_queries(client, url) == small


def test_employer_dashboard_query_count_is_constant(client):
    c = make_company()
    make_application(make_posting(c))
    client.force_login(c.owner)
    url = reverse("employer_dashboard")
    client.get(url)
    small = count_queries(client, url)
    for _ in range(8):
        make_application(make_posting(c))
    assert count_queries(client, url) == small


def test_officer_pages_query_count_is_constant(client):
    client.force_login(make_user("off@example.com", User.Role.OFFICER))
    c = make_company()
    make_application(make_posting(c))
    urls = [reverse("officer_dashboard"), reverse("placement_summary")]
    for url in urls:
        client.get(url)
    small = [count_queries(client, url) for url in urls]
    for _ in range(8):
        make_application(make_posting(make_company()))
    assert [count_queries(client, url) for url in urls] == small
