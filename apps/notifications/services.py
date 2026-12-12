import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction

from apps.accounts.models import User

from .models import Notification

logger = logging.getLogger(__name__)


def group_name(user_id):
    return f"user_{user_id}"


def _safe_url(url):
    """Only internal absolute paths are stored; anything else is dropped."""
    url = (url or "").strip()
    if url.startswith("/") and not url.startswith("//"):
        return url[:255]
    return ""


def _payload(notification):
    return {
        "id": notification.pk,
        "kind": notification.kind,
        "title": notification.title,
        "body": notification.body,
        "url": notification.url,
        "created_at": notification.created_at.isoformat(),
    }


def _push(user_id, payload):
    """Best effort: a failed push must never break the business action."""
    try:
        layer = get_channel_layer()
        if layer is None:
            return
        async_to_sync(layer.group_send)(
            group_name(user_id),
            {"type": "notify.message", "notification": payload},
        )
    except Exception:
        logger.warning("notification push failed for user %s", user_id, exc_info=True)


def notify(user, kind, title, body="", url=""):
    notification = Notification.objects.create(
        recipient=user,
        kind=kind,
        title=title[:120],
        body=(body or "")[:500],
        url=_safe_url(url),
    )
    payload = _payload(notification)
    transaction.on_commit(lambda: _push(user.pk, payload))
    return notification


def notify_officers(kind, title, body="", url=""):
    for officer in User.objects.filter(role=User.Role.OFFICER, is_active=True):
        notify(officer, kind, title, body, url)


def unread_count(user):
    return Notification.objects.filter(recipient=user, is_read=False).count()


def mark_all_read(user):
    return Notification.objects.filter(recipient=user, is_read=False).update(
        is_read=True
    )
