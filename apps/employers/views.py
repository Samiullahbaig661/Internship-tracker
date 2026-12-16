from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.accounts.permissions import require_role
from apps.core.exceptions import InvalidTransition
from apps.postings.models import Posting

from . import services
from .forms import CompanyForm, RejectionForm
from .models import Company


@require_role(User.Role.OFFICER)
def officer_company_list(request):
    status = request.GET.get("status", Company.ApprovalStatus.PENDING)
    qs = Company.objects.select_related("owner", "reviewed_by").order_by("-created_at")
    if status in Company.ApprovalStatus.values:
        qs = qs.filter(approval_status=status)
    page = Paginator(qs, 15).get_page(request.GET.get("page"))
    return render(
        request,
        "employers/officer_company_list.html",
        {
            "page": page,
            "status": status,
            "statuses": Company.ApprovalStatus.choices,
        },
    )


@require_role(User.Role.OFFICER)
def officer_company_detail(request, pk):
    company = get_object_or_404(
        Company.objects.select_related("owner", "reviewed_by"), pk=pk
    )
    return render(
        request,
        "employers/officer_company_detail.html",
        {
            "company": company,
            "reject_form": RejectionForm(),
            "posting_total": company.postings.count(),
            "open_postings": company.postings.filter(
                status=Posting.Status.APPROVED
            ).count(),
        },
    )


@require_role(User.Role.OFFICER)
@require_POST
def officer_company_approve(request, pk):
    try:
        services.approve_company(pk, request.user, request)
        messages.success(request, "Company approved.")
    except InvalidTransition as exc:
        messages.error(request, str(exc))
    return redirect("employers:officer_company_detail", pk=pk)


@require_role(User.Role.OFFICER)
@require_POST
def officer_company_reject(request, pk):
    form = RejectionForm(request.POST)
    if not form.is_valid():
        messages.error(
            request, "Please give a rejection reason of at least 10 characters."
        )
    else:
        try:
            services.reject_company(
                pk, request.user, form.cleaned_data["reason"], request
            )
            messages.success(request, "Company rejected.")
        except InvalidTransition as exc:
            messages.error(request, str(exc))
    return redirect("employers:officer_company_detail", pk=pk)


@require_role(User.Role.EMPLOYER)
def company_edit(request):
    company = get_object_or_404(Company, owner=request.user)
    if company.approval_status != Company.ApprovalStatus.REJECTED:
        messages.error(request, "Your company can only be edited after a rejection.")
        return redirect("employer_pending")
    form = CompanyForm(request.POST or None, instance=company)
    if request.method == "POST" and form.is_valid():
        try:
            services.resubmit_company(
                company.pk, request.user, form.cleaned_data, request
            )
            messages.success(request, "Company resubmitted for review.")
            return redirect("employer_pending")
        except InvalidTransition as exc:
            messages.error(request, str(exc))
    return render(
        request,
        "employers/company_form.html",
        {"form": form, "company": company},
    )
