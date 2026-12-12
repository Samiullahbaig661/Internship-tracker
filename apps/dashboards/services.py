from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.applications.models import Application, Interview
from apps.employers.models import Company
from apps.postings.models import Posting
from apps.students.models import StudentProfile
from apps.students.services import profile_missing_items

S = Application.Status
LIVE_POSTING_STATUSES = (Posting.Status.APPROVED, Posting.Status.CLOSED)


def _counts(queryset, field):
    """{value: count} in one grouped query (order_by() clears the default ordering)."""
    return {
        row[field]: row["n"]
        for row in queryset.values(field).annotate(n=Count("pk")).order_by()
    }


def _rows(counts, choices):
    return [(value, label, counts.get(value, 0)) for value, label in choices]


# ---------------- student ----------------
def _upcoming_interviews(profile, now, limit=5):
    interviews = (
        Interview.objects.filter(
            application__student=profile,
            application__status=S.INTERVIEW_SCHEDULED,
        )
        .select_related("application__posting__company")
        .order_by("application_id", "-created_at", "-pk")
    )
    latest = {}
    for interview in interviews:
        latest.setdefault(interview.application_id, interview)  # newest per application
    upcoming = [i for i in latest.values() if i.scheduled_at >= now]
    return sorted(upcoming, key=lambda i: i.scheduled_at)[:limit]


def recommended_postings(profile, limit=5):
    skill_ids = list(profile.skills.values_list("pk", flat=True))
    if not skill_ids:
        return []
    applied = Application.objects.filter(student=profile).values("posting_id")
    return list(
        Posting.objects.open()
        .exclude(pk__in=applied)
        .annotate(
            matches=Count("required_skills", filter=Q(required_skills__in=skill_ids))
        )
        .filter(matches__gt=0)
        .select_related("company")
        .order_by("-matches", "deadline")[:limit]
    )


def student_dashboard(user):
    profile = StudentProfile.objects.filter(user=user).first()
    if profile is None:
        return {"profile": None}
    applications = Application.objects.filter(student=profile)
    return {
        "profile": profile,
        "missing": profile_missing_items(profile),
        "status_rows": _rows(_counts(applications, "status"), S.choices),
        "recent": list(applications.select_related("posting__company")[:5]),
        "upcoming": _upcoming_interviews(profile, timezone.now()),
        "recommended": recommended_postings(profile),
    }


# ---------------- employer ----------------
def employer_dashboard(company):
    postings = Posting.objects.filter(company=company)
    applications = Application.objects.filter(posting__company=company)
    return {
        "company": company,
        "posting_status_rows": _rows(
            _counts(postings, "status"), Posting.Status.choices
        ),
        "application_status_rows": _rows(_counts(applications, "status"), S.choices),
        "awaiting_review": applications.filter(status=S.SUBMITTED).count(),
        "postings": list(
            postings.annotate(
                applicants=Count("applications"),
                new_applicants=Count(
                    "applications", filter=Q(applications__status=S.SUBMITTED)
                ),
                selected=Count(
                    "applications", filter=Q(applications__status=S.SELECTED)
                ),
            ).order_by("-created_at")[:10]
        ),
        "recent": list(applications.select_related("posting")[:5]),
    }


# ---------------- officer ----------------
def placement_totals():
    positions = (
        Posting.objects.filter(status__in=LIVE_POSTING_STATUSES).aggregate(
            total=Sum("positions")
        )["total"]
        or 0
    )
    selected = Application.objects.filter(
        status=S.SELECTED, posting__status__in=LIVE_POSTING_STATUSES
    ).count()
    placed_students = (
        Application.objects.filter(status=S.SELECTED)
        .values("student")
        .distinct()
        .order_by()
        .count()
    )
    return {
        "positions": positions,
        "selected": selected,
        "fill_rate": round(100 * selected / positions) if positions else 0,
        "placed_students": placed_students,
        "total_students": StudentProfile.objects.count(),
    }


def officer_dashboard():
    return {
        "pending_companies": Company.objects.filter(
            approval_status=Company.ApprovalStatus.PENDING
        ).count(),
        "pending_postings": Posting.objects.filter(
            status=Posting.Status.PENDING_APPROVAL
        ).count(),
        "totals": placement_totals(),
        "company_status_rows": _rows(
            _counts(Company.objects.all(), "approval_status"),
            Company.ApprovalStatus.choices,
        ),
        "posting_status_rows": _rows(
            _counts(Posting.objects.all(), "status"), Posting.Status.choices
        ),
        "application_status_rows": _rows(
            _counts(Application.objects.all(), "status"), S.choices
        ),
    }


def placement_rows(status="", q=""):
    qs = Posting.objects.select_related("company").annotate(
        applicants=Count("applications"),
        selected=Count("applications", filter=Q(applications__status=S.SELECTED)),
    )
    if status in Posting.Status.values:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(company__name__icontains=q))
    return qs.order_by("-created_at")
