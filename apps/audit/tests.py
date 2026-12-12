from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.audit.services import record_event


def _user(email, role):
    return User.objects.create_user(
        email=email, password="Str0ng-pass-123", full_name="Test User", role=role
    )


@pytest.mark.django_db
def test_record_event_without_request(django_user_model):
    user = django_user_model.objects.create_user(
        email="audit@example.com",
        password="Str0ng-pass-123",
        full_name="Audit User",
        role="STUDENT",
    )
    event = record_event(None, "test_action", actor=user)
    assert event.ip_address is None
    assert AuditLog.objects.filter(action="test_action", actor=user).exists()


@pytest.mark.django_db
def test_audit_viewer_is_officer_only(client):
    url = reverse("audit:log_list")
    assert client.get(url).status_code == 302
    for role, email in [
        (User.Role.STUDENT, "s@example.com"),
        (User.Role.EMPLOYER, "e@example.com"),
    ]:
        client.force_login(_user(email, role))
        assert client.get(url).status_code == 403
    client.force_login(_user("o@example.com", User.Role.OFFICER))
    assert client.get(url).status_code == 200


@pytest.mark.django_db
def test_audit_viewer_filters_and_paginates(client):
    officer = _user("o@example.com", User.Role.OFFICER)
    student = _user("s@example.com", User.Role.STUDENT)
    for _ in range(30):
        record_event(None, "bulk_event", actor=student)
    record_event(None, "special_event", actor=officer)
    client.force_login(officer)
    url = reverse("audit:log_list")
    assert len(client.get(url).context["page"]) == 25
    assert len(client.get(url, {"page": 2}).context["page"]) == 7
    only = client.get(url, {"action": "special_event"}).context["page"]
    assert [e.action for e in only] == ["special_event"]
    assert len(client.get(url, {"actor": "s@exam"}).context["page"]) == 25
    assert (
        len(client.get(url, {"role": "OFFICER"}).context["page"]) == 1
    )  # only the officer's event
    today = timezone.localdate()
    assert len(client.get(url, {"date_from": today.isoformat()}).context["page"]) == 25
    tomorrow = (today + timedelta(days=1)).isoformat()
    assert len(client.get(url, {"date_from": tomorrow}).context["page"]) == 0
    assert client.get(url, {"date_from": "not-a-date"}).status_code == 200
