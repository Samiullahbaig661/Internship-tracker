from types import SimpleNamespace
from unittest.mock import patch

import pytest
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from channels.testing import WebsocketCommunicator
from django.contrib.auth.models import AnonymousUser
from django.urls import reverse

from apps.accounts.models import User
from apps.applications import services as app_services
from apps.applications.models import Application
from apps.applications.tests import (
    interview_data,
    make_application,
    make_company,
    make_posting,
    make_ready_student,
    make_user,
)
from apps.employers import services as company_services
from apps.employers.models import Company
from apps.notifications import services
from apps.notifications.consumers import NotificationConsumer
from apps.notifications.models import Notification
from apps.postings import services as posting_services
from apps.postings.models import Posting

pytestmark = pytest.mark.django_db
S = Application.Status


@pytest.fixture(autouse=True)
def private_media(settings, tmp_path):
    settings.PRIVATE_MEDIA_ROOT = tmp_path


def kinds_for(user):
    return list(
        Notification.objects.filter(recipient=user)
        .order_by("pk")
        .values_list("kind", flat=True)
    )


# ---------------- services ----------------
def test_notify_persists_and_pushes_after_commit(django_capture_on_commit_callbacks):
    user = make_user("n1@example.com", User.Role.STUDENT)
    with patch("apps.notifications.services._push") as push:
        with django_capture_on_commit_callbacks(execute=True):
            n = services.notify(user, "test", "Hello", "Body", "/student/")
        push.assert_called_once()
    assert push.call_args.args[0] == user.pk
    assert push.call_args.args[1]["title"] == "Hello"
    assert n.url == "/student/" and not n.is_read


@pytest.mark.parametrize(
    "bad", ["https://evil.example/x", "//evil.example", "javascript:alert(1)", "evil"]
)
def test_unsafe_urls_are_dropped(bad):
    user = make_user("n2@example.com", User.Role.STUDENT)
    assert services.notify(user, "k", "t", "b", bad).url == ""


def test_push_failure_is_swallowed():
    with patch(
        "apps.notifications.services.get_channel_layer",
        side_effect=RuntimeError("redis down"),
    ):
        services._push(1, {"title": "x"})  # must not raise


def test_notify_officers_skips_inactive_and_other_roles():
    active = make_user("o1@example.com", User.Role.OFFICER)
    inactive = make_user("o2@example.com", User.Role.OFFICER)
    User.objects.filter(pk=inactive.pk).update(is_active=False)
    student = make_user("s@example.com", User.Role.STUDENT)
    services.notify_officers("k", "t")
    assert Notification.objects.filter(recipient=active).count() == 1
    assert not Notification.objects.filter(recipient__in=[inactive, student]).exists()


# ---------------- consumer ----------------
def communicator_for(user):
    comm = WebsocketCommunicator(NotificationConsumer.as_asgi(), "/ws/notifications/")
    comm.scope["user"] = user
    return comm


def test_anonymous_socket_is_rejected():
    async def run():
        comm = communicator_for(AnonymousUser())
        connected, _ = await comm.connect()
        assert not connected

    async_to_sync(run)()


def test_authenticated_socket_receives_only_its_own_group():
    user = SimpleNamespace(pk=7, is_authenticated=True)

    async def run():
        comm = communicator_for(user)
        connected, _ = await comm.connect()
        assert connected
        assert (await comm.receive_json_from())["type"] == "connected"
        layer = get_channel_layer()
        await layer.group_send(
            "user_8", {"type": "notify.message", "notification": {"id": 0}}
        )
        await layer.group_send(
            "user_7",
            {"type": "notify.message", "notification": {"id": 1, "title": "Hi"}},
        )
        message = await comm.receive_json_from()
        assert message == {
            "type": "notification",
            "notification": {"id": 1, "title": "Hi"},
        }
        assert await comm.receive_nothing()
        await comm.disconnect()

    async_to_sync(run)()


# ---------------- hooks ----------------
def test_employer_registration_notifies_officers(client):
    officer = make_user("off@example.com", User.Role.OFFICER)
    client.post(
        "/register/employer/",
        {
            "full_name": "Sara Ali",
            "email": "hr@techcorp.example",
            "password1": "InternTrack#2026",
            "password2": "InternTrack#2026",
            "company_name": "TechCorp",
            "industry": "Software",
            "website": "https://techcorp.example",
            "location": "Karachi",
            "contact_phone": "+922112345678",
            "description": "A software company hiring interns.",
        },
    )
    assert kinds_for(officer) == ["company_pending_review"]


def test_company_review_notifies_owner_and_resubmit_notifies_officers():
    officer = make_user("off@example.com", User.Role.OFFICER)
    c = make_company()
    Company.objects.filter(pk=c.pk).update(
        approval_status=Company.ApprovalStatus.PENDING
    )
    company_services.approve_company(c.pk, officer)
    assert kinds_for(c.owner) == ["company_approved"]
    rejected = make_company()
    Company.objects.filter(pk=rejected.pk).update(
        approval_status=Company.ApprovalStatus.PENDING
    )
    company_services.reject_company(rejected.pk, officer, "Incomplete company details.")
    assert kinds_for(rejected.owner) == ["company_rejected"]
    data = {
        "name": "New Name",
        "industry": "Software",
        "website": "",
        "description": "d",
        "location": "Karachi",
        "contact_person": "Emp",
        "contact_phone": "0300-1234567",
    }
    company_services.resubmit_company(rejected.pk, rejected.owner, data)
    assert kinds_for(officer) == ["company_pending_review"]


def test_posting_workflow_notifications():
    officer = make_user("off@example.com", User.Role.OFFICER)
    c = make_company()
    p = make_posting(c, status=Posting.Status.DRAFT)
    posting_services.submit_posting(p.pk, c.owner)
    assert kinds_for(officer) == ["posting_pending_review"]
    posting_services.approve_posting(p.pk, officer)
    assert kinds_for(c.owner) == ["posting_approved"]
    data = {
        "title": "New title",
        "description": p.description,
        "location": p.location,
        "work_mode": p.work_mode,
        "duration_weeks": p.duration_weeks,
        "stipend": p.stipend,
        "positions": p.positions,
        "deadline": p.deadline,
    }
    posting_services.update_posting(p.pk, c.owner, data, [])
    assert kinds_for(officer) == ["posting_pending_review", "posting_pending_review"]
    posting_services.reject_posting(p.pk, officer, "Needs more detail please.")
    assert kinds_for(c.owner) == ["posting_approved", "posting_rejected"]


def test_application_workflow_notifications():
    c = make_company()
    posting = make_posting(c)
    profile = make_ready_student()
    app = app_services.apply(profile.user, posting.pk)
    assert kinds_for(c.owner) == ["application_submitted"]
    app_services.change_status(app.pk, S.UNDER_REVIEW, c.owner)
    note = Notification.objects.get(recipient=profile.user)
    assert note.kind == "application_status" and "Under review" in note.body
    assert note.url == reverse("applications:student_application_detail", args=[app.pk])
    app_services.withdraw(app.pk, profile.user)
    assert kinds_for(c.owner)[-1] == "application_withdrawn"


def test_scheduling_interview_sends_exactly_one_student_notification():
    c = make_company()
    app = make_application(make_posting(c), status=S.SHORTLISTED)
    app_services.schedule_interview(app.pk, c.owner, interview_data())
    assert kinds_for(app.student.user) == ["interview_scheduled"]
    app_services.schedule_interview(app.pk, c.owner, interview_data())
    assert kinds_for(app.student.user) == ["interview_scheduled", "interview_scheduled"]
    assert Notification.objects.filter(
        recipient=app.student.user, title="Interview rescheduled"
    ).exists()


# ---------------- views ----------------
def test_list_shows_only_own_and_filters_unread(client):
    me = make_user("me@example.com", User.Role.STUDENT)
    other = make_user("other@example.com", User.Role.STUDENT)
    read = services.notify(me, "k", "Old one")
    Notification.objects.filter(pk=read.pk).update(is_read=True)
    services.notify(me, "k", "New one")
    services.notify(other, "k", "Not mine")
    client.force_login(me)
    resp = client.get(reverse("notifications:list"))
    assert resp.status_code == 200
    assert {n.title for n in resp.context["page"]} == {"Old one", "New one"}
    assert resp.context["unread_notification_count"] == 1
    unread = client.get(reverse("notifications:list"), {"filter": "unread"})
    assert {n.title for n in unread.context["page"]} == {"New one"}


def test_open_marks_read_and_redirects_to_target(client):
    me = make_user("me@example.com", User.Role.STUDENT)
    n = services.notify(me, "k", "Go", "", "/student/applications/")
    client.force_login(me)
    url = reverse("notifications:open", args=[n.pk])
    assert client.get(url).status_code == 405
    resp = client.post(url)
    assert resp.status_code == 302 and resp.url == "/student/applications/"
    n.refresh_from_db()
    assert n.is_read
    blank = services.notify(me, "k", "No link")
    resp = client.post(reverse("notifications:open", args=[blank.pk]))
    assert resp.url == reverse("notifications:list")


def test_cannot_open_someone_elses_notification(client):
    other = make_user("other@example.com", User.Role.STUDENT)
    n = services.notify(other, "k", "Private")
    client.force_login(make_user("me@example.com", User.Role.EMPLOYER))
    assert client.post(reverse("notifications:open", args=[n.pk])).status_code == 404
    n.refresh_from_db()
    assert not n.is_read


def test_read_all_and_unread_count_endpoint(client):
    me = make_user("me@example.com", User.Role.OFFICER)
    services.notify(me, "k", "a")
    services.notify(me, "k", "b")
    client.force_login(me)
    assert client.get(reverse("notifications:unread_count")).json() == {"unread": 2}
    client.post(reverse("notifications:read_all"))
    assert client.get(reverse("notifications:unread_count")).json() == {"unread": 0}


def test_anonymous_is_redirected_to_login(client):
    resp = client.get(reverse("notifications:list"))
    assert resp.status_code == 302 and resp.url.startswith("/login/")
