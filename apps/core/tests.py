from io import StringIO

import pytest
from django.core.management import call_command
from django.test import Client, SimpleTestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.applications.models import Application
from apps.applications.tests import (
    PW,
    make_company,
    make_posting,
    make_ready_student,
    make_user,
)
from apps.employers.models import Company
from apps.postings.models import Posting


class LandingPageTests(SimpleTestCase):
    def test_home_page_renders_product_name_and_registration_action(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "InternTrack")
        self.assertContains(response, "Get Started")


ROLE_PAGES = [
    ("student_dashboard", User.Role.STUDENT),
    ("student_profile", User.Role.STUDENT),
    ("postings:browse", User.Role.STUDENT),
    ("applications:student_application_list", User.Role.STUDENT),
    ("employer_dashboard", User.Role.EMPLOYER),
    ("postings:employer_posting_list", User.Role.EMPLOYER),
    ("officer_dashboard", User.Role.OFFICER),
    ("placement_summary", User.Role.OFFICER),
    ("audit:log_list", User.Role.OFFICER),
    ("employers:officer_company_list", User.Role.OFFICER),
    ("postings:officer_posting_list", User.Role.OFFICER),
]
ANONYMOUS_PAGES = [name for name, _role in ROLE_PAGES] + [
    "notifications:list",
    "password_change",
]


@pytest.fixture
def private_media(settings, tmp_path):
    settings.PRIVATE_MEDIA_ROOT = tmp_path


@pytest.mark.django_db
@pytest.mark.parametrize("name", ANONYMOUS_PAGES)
def test_protected_pages_redirect_anonymous_users_to_login(client, name):
    resp = client.get(reverse(name))
    assert resp.status_code == 302 and resp.url.startswith("/login/")


@pytest.mark.django_db
@pytest.mark.parametrize("name,allowed", ROLE_PAGES)
def test_every_role_page_rejects_the_other_roles(client, name, allowed):
    for role in User.Role.values:
        if role == allowed:
            continue
        client.force_login(make_user(f"{role.lower()}-{name}@example.com", role))
        assert client.get(reverse(name)).status_code == 403, (name, role)


@pytest.mark.django_db
def test_post_without_csrf_token_is_rejected():
    strict = Client(enforce_csrf_checks=True)
    strict.force_login(make_user("csrf@example.com", User.Role.STUDENT))
    assert strict.post(reverse("notifications:read_all")).status_code == 403


@pytest.mark.django_db
def test_login_ignores_external_next_parameter(client):
    make_user("redirect@example.com", User.Role.STUDENT)
    resp = client.post(
        "/login/?next=https://evil.example/phish",
        {"email": "redirect@example.com", "password": PW},
    )
    assert resp.status_code == 302
    assert resp.url == reverse("student_dashboard")


@pytest.mark.django_db
def test_session_cookie_is_httponly_and_frame_denied(client):
    make_user("cookie@example.com", User.Role.STUDENT)
    resp = client.post("/login/", {"email": "cookie@example.com", "password": PW})
    assert resp.status_code == 302
    assert client.cookies["sessionid"]["httponly"]
    assert client.get(reverse("home")).headers["X-Frame-Options"] == "DENY"


@pytest.mark.django_db
def test_user_supplied_html_is_escaped(client, private_media):
    posting = make_posting(make_company())
    Posting.objects.filter(pk=posting.pk).update(title="<script>alert(1)</script>")
    client.force_login(make_ready_student().user)
    body = client.get(reverse("postings:browse")).content
    assert b"<script>alert(1)</script>" not in body
    assert b"&lt;script&gt;alert(1)&lt;/script&gt;" in body


@pytest.mark.django_db
@pytest.mark.parametrize("path", ["/media/cv/1/v1.pdf", "/private_media/cv/1/v1.pdf"])
def test_private_uploads_have_no_public_url(client, path):
    assert client.get(path).status_code == 404


# ---------------- seed_demo ----------------
@pytest.mark.django_db
def test_seed_demo_builds_a_complete_demo_and_is_idempotent(private_media):
    out = StringIO()
    call_command("seed_demo", "--force", stdout=out)
    assert "Capacity rule demonstrated" in out.getvalue()
    assert Company.objects.filter(approval_status="APPROVED").count() == 2
    assert Company.objects.filter(approval_status="PENDING").count() == 1
    assert Company.objects.filter(approval_status="REJECTED").count() == 1
    statuses = set(Posting.objects.values_list("status", flat=True))
    assert {"APPROVED", "PENDING_APPROVAL", "DRAFT", "CLOSED"} <= statuses
    app_statuses = set(Application.objects.values_list("status", flat=True))
    assert {
        "SUBMITTED",
        "UNDER_REVIEW",
        "INTERVIEW_SCHEDULED",
        "SELECTED",
        "REJECTED",
        "WITHDRAWN",
    } <= app_statuses
    officer = User.objects.get(email="officer@demo.interntrack.test")
    assert officer.check_password("InternTrack#Demo2026")
    users_before = User.objects.count()
    again = StringIO()
    call_command("seed_demo", "--force", stdout=again)
    assert "already present" in again.getvalue()
    assert User.objects.count() == users_before


@pytest.mark.django_db
def test_seed_demo_refuses_without_force_when_debug_is_off():
    from django.core.management.base import CommandError

    with pytest.raises(CommandError):
        call_command("seed_demo")


# ---------------- routing ----------------
def test_asgi_routes_websockets_and_http():
    from apps.notifications.routing import websocket_urlpatterns
    from config.asgi import application

    assert any("ws/notifications/" in str(p.pattern) for p in websocket_urlpatterns)
    assert {"http", "websocket"} <= set(application.application_mapping)
