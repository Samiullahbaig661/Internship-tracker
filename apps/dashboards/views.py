import csv

from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.permissions import require_role
from apps.audit.models import AuditLog
from apps.audit.services import record_event
from apps.employers.permissions import require_approved_company
from apps.postings.models import Posting

from . import services


@require_role(User.Role.STUDENT)
def student_dashboard(request):
    return render(
        request, "dashboards/student_new.html", services.student_dashboard(request.user)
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
    from apps.employers.models import Company

    base_context = services.officer_dashboard()
    totals = base_context["totals"]

    # Extract company status counts
    company_counts = {row[0]: row[2] for row in base_context["company_status_rows"]}
    posting_counts = {row[0]: row[2] for row in base_context["posting_status_rows"]}

    context = {
        # Preserve original context for test compatibility
        "totals": totals,
        "pending_companies": base_context["pending_companies"],
        "pending_postings": base_context["pending_postings"],
        # Template-specific metrics
        "placement_pct": totals["fill_rate"],
        "selected_count": totals["selected"],
        "total_positions": totals["positions"],
        "placed_students": totals["placed_students"],
        "total_students": totals["total_students"],
        # Company status counts
        "approved_companies": company_counts.get(Company.ApprovalStatus.APPROVED, 0),
        "rejected_companies": company_counts.get(Company.ApprovalStatus.REJECTED, 0),
        # Posting status counts
        "open_postings": posting_counts.get(Posting.Status.APPROVED, 0),
        "closed_postings": posting_counts.get(Posting.Status.CLOSED, 0),
        # Recent activity
        "recent_events": list(
            AuditLog.objects.select_related("actor").order_by("-created_at", "-pk")[:8]
        ),
    }

    return render(request, "dashboards/officer_new.html", context)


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


CSV_HEADERS = [
    "Posting",
    "Company",
    "Status",
    "Positions",
    "Applicants",
    "Selected",
    "Fill rate (%)",
    "Deadline",
]


def _csv_safe(value):
    """Stop spreadsheet formula injection from user-entered text."""
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@require_role(User.Role.OFFICER)
def placement_export_csv(request):
    status = request.GET.get("status", "")
    q = request.GET.get("q", "").strip()[:100]
    rows = list(services.placement_rows(status, q))

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    filename = f"placement-summary-{timezone.localdate():%Y-%m-%d}.csv"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response.write("\ufeff")  # BOM so Excel opens UTF-8 correctly
    writer = csv.writer(response)
    writer.writerow(CSV_HEADERS)
    for p in rows:
        fill = round(100 * p.selected / p.positions) if p.positions else 0
        deadline = (
            timezone.localtime(p.deadline).strftime("%Y-%m-%d %H:%M")
            if p.deadline
            else ""
        )
        writer.writerow(
            [
                _csv_safe(p.title),
                _csv_safe(p.company.name),
                p.get_status_display(),
                p.positions,
                p.applicants,
                p.selected,
                fill,
                deadline,
            ]
        )

    record_event(
        request,
        "placement_summary_exported",
        actor=request.user,
        metadata={"status": status, "q": q, "rows": len(rows)},
    )
    return response
