import pytest

from apps.audit.models import AuditLog
from apps.audit.services import record_event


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
