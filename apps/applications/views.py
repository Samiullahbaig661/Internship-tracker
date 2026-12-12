from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.accounts.permissions import require_role
from apps.core.exceptions import DuplicateApplication, InvalidTransition
from apps.employers.permissions import require_approved_company
from apps.postings.models import Posting

from . import services
from .forms import ApplyForm, InterviewForm, StatusForm
from .models import Application

S = Application.Status
DETAIL_QS = Application.objects.select_related(
    "student__user", "posting__company", "cv_version"
).prefetch_related("history__actor", "interviews")


# ---------- student ----------
@require_role(User.Role.STUDENT)
@require_POST
def apply(request, posting_pk):
    form = ApplyForm(request.POST)
    if not form.is_valid():
        messages.error(request, "The cover note must be 1000 characters or fewer.")
        return redirect("postings:browse")
    try:
        application = services.apply(
            request.user, posting_pk, form.cleaned_data["cover_note"], request
        )
    except DuplicateApplication as exc:
        messages.error(request, str(exc))
        return redirect("applications:student_application_list")
    except InvalidTransition as exc:
        messages.error(request, str(exc))
        return redirect("postings:browse")
    messages.success(request, "Application submitted.")
    return redirect("applications:student_application_detail", pk=application.pk)


@require_role(User.Role.STUDENT)
def student_application_list(request):
    status = request.GET.get("status", "")
    qs = Application.objects.filter(student__user=request.user).select_related(
        "posting__company"
    )
    if status in S.values:
        qs = qs.filter(status=status)
    page = Paginator(qs, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "applications/student_list.html",
        {"page": page, "status": status, "statuses": S.choices},
    )


@require_role(User.Role.STUDENT)
def student_application_detail(request, pk):
    application = get_object_or_404(DETAIL_QS, pk=pk, student__user=request.user)
    return render(
        request,
        "applications/student_detail.html",
        {
            "application": application,
            "interview": application.interviews.first(),
            "can_withdraw": services.can_withdraw(application),
        },
    )


@require_role(User.Role.STUDENT)
@require_POST
def student_application_withdraw(request, pk):
    get_object_or_404(Application, pk=pk, student__user=request.user)
    try:
        services.withdraw(pk, request.user, request)
        messages.success(request, "Application withdrawn.")
    except InvalidTransition as exc:
        messages.error(request, str(exc))
    return redirect("applications:student_application_detail", pk=pk)


# ---------- employer ----------
@require_role(User.Role.EMPLOYER)
@require_approved_company
def employer_posting_applications(request, posting_pk):
    posting = get_object_or_404(Posting, pk=posting_pk, company__owner=request.user)
    status = request.GET.get("status", "")
    qs = posting.applications.select_related("student__user")
    if status in S.values:
        qs = qs.filter(status=status)
    page = Paginator(qs, 15).get_page(request.GET.get("page"))
    filled = posting.applications.filter(status=S.SELECTED).count()
    return render(
        request,
        "applications/employer_list.html",
        {
            "posting": posting,
            "page": page,
            "status": status,
            "statuses": S.choices,
            "filled": filled,
        },
    )


@require_role(User.Role.EMPLOYER)
@require_approved_company
def employer_application_detail(request, pk):
    application = get_object_or_404(
        DETAIL_QS, pk=pk, posting__company__owner=request.user
    )
    return render(
        request,
        "applications/employer_detail.html",
        {
            "application": application,
            "interview": application.interviews.first(),
            "actions": services.employer_actions(application),
            "can_schedule": application.status
            in (S.SHORTLISTED, S.INTERVIEW_SCHEDULED),
            "interview_form": InterviewForm(),
        },
    )


@require_role(User.Role.EMPLOYER)
@require_approved_company
@require_POST
def employer_application_status(request, pk):
    get_object_or_404(Application, pk=pk, posting__company__owner=request.user)
    form = StatusForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Choose a valid status.")
    else:
        try:
            services.change_status(
                pk,
                form.cleaned_data["to_status"],
                request.user,
                form.cleaned_data["note"],
                request,
            )
            messages.success(request, "Application updated.")
        except InvalidTransition as exc:
            messages.error(request, str(exc))
    return redirect("applications:employer_application_detail", pk=pk)


@require_role(User.Role.EMPLOYER)
@require_approved_company
@require_POST
def employer_application_interview(request, pk):
    get_object_or_404(Application, pk=pk, posting__company__owner=request.user)
    form = InterviewForm(request.POST)
    if not form.is_valid():
        messages.error(
            request, "; ".join(e for errs in form.errors.values() for e in errs)
        )
    else:
        try:
            services.schedule_interview(pk, request.user, form.cleaned_data, request)
            messages.success(request, "Interview scheduled.")
        except InvalidTransition as exc:
            messages.error(request, str(exc))
    return redirect("applications:employer_application_detail", pk=pk)
