from functools import wraps

from django.shortcuts import redirect

from .models import Company


def require_approved_company(view):
    """Use after @require_role(EMPLOYER). Redirects, not 403: not-yet-approved is a normal state."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        company = getattr(request.user, "company", None)
        if (
            company is None
            or company.approval_status != Company.ApprovalStatus.APPROVED
        ):
            return redirect("employer_pending")
        return view(request, *args, **kwargs)

    return wrapper
