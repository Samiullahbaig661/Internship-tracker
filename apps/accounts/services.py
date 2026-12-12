import hashlib

from django.core.cache import cache
from django.urls import reverse

MAX_LOGIN_FAILURES = 5
LOCKOUT_SECONDS = 10 * 60


def _key(email):
    digest = hashlib.sha256(email.strip().lower().encode()).hexdigest()
    return f"login-failures:{digest}"


def login_is_locked(email):
    return cache.get(_key(email), 0) >= MAX_LOGIN_FAILURES


def record_login_failure(email):
    key = _key(email)
    try:
        cache.add(key, 0, LOCKOUT_SECONDS)
        failures = cache.incr(key)
    except ValueError:
        cache.set(key, 1, LOCKOUT_SECONDS)
        failures = 1
    return failures >= MAX_LOGIN_FAILURES


def clear_login_failures(email):
    cache.delete(_key(email))


def home_url_for(user) -> str:
    """Single source of truth for where a logged-in user lands."""
    from apps.accounts.models import User
    from apps.employers.models import Company

    if user.role == User.Role.OFFICER:
        return reverse("officer_dashboard")
    if user.role == User.Role.EMPLOYER:
        company = getattr(user, "company", None)
        if (
            company is not None
            and company.approval_status == Company.ApprovalStatus.APPROVED
        ):
            return reverse("employer_dashboard")
        return reverse("employer_pending")
    return reverse("student_dashboard")
