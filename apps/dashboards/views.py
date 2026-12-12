from django.core.paginator import Paginator
from django.shortcuts import render

from apps.accounts.models import User
from apps.accounts.permissions import require_role
from apps.audit.models import AuditLog
from apps.employers.permissions import require_approved_company
from apps.postings.models import Posting

from . import services


@require_role(User.Role.STUDENT)
def student_dashboard(request):
    return render(
        request, "dashboards/student.html", services.student_dashboard(request.user)
    )


@require_role(User.Role.EMPLOYER)
@require_approved_company
def employer_dashboard(request):
    return render(
        request,
        "dashboards/employer.html",
        services.employer_dashboard(request.user.company),
    )


@require_role(User.Role.OFFICER)
def officer_dashboard(request):
    context = services.officer_dashboard()
    context["recent_events"] = list(
        AuditLog.objects.select_related("actor").order_by("-created_at", "-pk")[:8]
    )
    return render(request, "dashboards/officer.html", context)


@require_role(User.Role.OFFICER)
def placement_summary(request):
    status = request.GET.get("status", "")
    q = request.GET.get("q", "").strip()[:100]
    page = Paginator(services.placement_rows(status, q), 15).get_page(
        request.GET.get("page")
    )
    query = request.GET.copy()
    query.pop("page", None)
    return render(
        request,
        "dashboards/placement.html",
        {
            "page": page,
            "status": status,
            "q": q,
            "statuses": Posting.Status.choices,
            "totals": services.placement_totals(),
            "querystring": query.urlencode(),
        },
    )
