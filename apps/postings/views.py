from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.accounts.permissions import require_role
from apps.applications.forms import ApplyForm
from apps.applications.models import Application
from apps.core.exceptions import InvalidTransition
from apps.employers.forms import RejectionForm
from apps.employers.permissions import require_approved_company
from apps.students.models import StudentProfile
from apps.students.services import profile_missing_items

from . import services
from .forms import PostingForm, SearchForm
from .models import Posting

BASE_QS = Posting.objects.select_related("company", "reviewed_by").prefetch_related(
    "required_skills"
)


def _own(request, pk):
    submitted = Application.Status.SUBMITTED
    selected = Application.Status.SELECTED
    return get_object_or_404(
        BASE_QS.annotate(
            applicants=Count("applications"),
            new_applicants=Count(
                "applications", filter=Q(applications__status=submitted)
            ),
            selected=Count("applications", filter=Q(applications__status=selected)),
        ),
        pk=pk,
        company__owner=request.user,
    )


def _form_data(form):
    data = {k: form.cleaned_data[k] for k in PostingForm.Meta.fields}
    return data, form.cleaned_data["skills_text"]


# ---------- employer ----------
@require_role(User.Role.EMPLOYER)
@require_approved_company
def employer_posting_list(request):
    status = request.GET.get("status", "")
    qs = BASE_QS.filter(company__owner=request.user).annotate(
        applicants=Count("applications")
    )
    if status in Posting.Status.values:
        qs = qs.filter(status=status)
    page = Paginator(qs, 15).get_page(request.GET.get("page"))
    return render(
        request,
        "postings/employer_list.html",
        {"page": page, "status": status, "statuses": Posting.Status.choices},
    )


@require_role(User.Role.EMPLOYER)
@require_approved_company
def employer_posting_create(request):
    form = PostingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data, skills = _form_data(form)
        try:
            posting = services.create_posting(
                request.user.company, data, skills, request
            )
        except InvalidTransition as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, "Draft saved. Submit it for approval when ready.")
            return redirect("postings:employer_posting_detail", pk=posting.pk)
    return render(
        request, "postings/posting_form.html", {"form": form, "posting": None}
    )


@require_role(User.Role.EMPLOYER)
@require_approved_company
def employer_posting_detail(request, pk):
    return render(
        request, "postings/employer_detail.html", {"posting": _own(request, pk)}
    )


@require_role(User.Role.EMPLOYER)
@require_approved_company
def employer_posting_edit(request, pk):
    posting = _own(request, pk)
    if posting.status == Posting.Status.CLOSED:
        messages.error(request, "Closed postings cannot be edited.")
        return redirect("postings:employer_posting_detail", pk=pk)
    form = PostingForm(request.POST or None, instance=posting)
    if request.method == "POST" and form.is_valid():
        data, skills = _form_data(form)
        try:
            updated = services.update_posting(pk, request.user, data, skills, request)
        except InvalidTransition as exc:
            messages.error(request, str(exc))
        else:
            if (
                posting.status == Posting.Status.APPROVED
                and updated.status == Posting.Status.PENDING_APPROVAL
            ):
                messages.warning(
                    request,
                    "Substantive changes need officer re-approval; the posting is hidden until then.",
                )
            else:
                messages.success(request, "Posting updated.")
            return redirect("postings:employer_posting_detail", pk=pk)
    return render(
        request, "postings/posting_form.html", {"form": form, "posting": posting}
    )


@require_role(User.Role.EMPLOYER)
@require_approved_company
@require_POST
def employer_posting_submit(request, pk):
    _own(request, pk)
    try:
        services.submit_posting(pk, request.user, request)
        messages.success(request, "Submitted for officer approval.")
    except InvalidTransition as exc:
        messages.error(request, str(exc))
    return redirect("postings:employer_posting_detail", pk=pk)


@require_role(User.Role.EMPLOYER)
@require_approved_company
@require_POST
def employer_posting_close(request, pk):
    _own(request, pk)
    try:
        services.close_posting(pk, request.user, request)
        messages.success(request, "Posting closed.")
    except InvalidTransition as exc:
        messages.error(request, str(exc))
    return redirect("postings:employer_posting_detail", pk=pk)


# ---------- officer ----------
@require_role(User.Role.OFFICER)
def officer_posting_list(request):
    status = request.GET.get("status", Posting.Status.PENDING_APPROVAL)
    if status == "all":
        status = ""
    qs = BASE_QS
    if status in Posting.Status.values:
        qs = qs.filter(status=status)
    page = Paginator(qs, 15).get_page(request.GET.get("page"))
    return render(
        request,
        "postings/officer_list.html",
        {"page": page, "status": status, "statuses": Posting.Status.choices},
    )


@require_role(User.Role.OFFICER)
def officer_posting_detail(request, pk):
    posting = get_object_or_404(BASE_QS, pk=pk)
    return render(
        request,
        "postings/officer_detail.html",
        {"posting": posting, "reject_form": RejectionForm()},
    )


@require_role(User.Role.OFFICER)
@require_POST
def officer_posting_approve(request, pk):
    try:
        services.approve_posting(pk, request.user, request)
        messages.success(request, "Posting approved.")
    except InvalidTransition as exc:
        messages.error(request, str(exc))
    return redirect("postings:officer_posting_detail", pk=pk)


@require_role(User.Role.OFFICER)
@require_POST
def officer_posting_reject(request, pk):
    form = RejectionForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Give a rejection reason of 10 to 500 characters.")
    else:
        try:
            services.reject_posting(
                pk, request.user, form.cleaned_data["reason"], request
            )
            messages.success(request, "Posting rejected.")
        except InvalidTransition as exc:
            messages.error(request, str(exc))
    return redirect("postings:officer_posting_detail", pk=pk)


# ---------- student ----------
@require_role(User.Role.STUDENT)
def browse(request):
    form = SearchForm(request.GET or None)
    params = form.cleaned_data if form.is_bound and form.is_valid() else {}
    qs = services.search_open_postings(**params)
    page = Paginator(qs, 10).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(
        request,
        "postings/browse.html",
        {"form": form, "page": page, "querystring": query.urlencode()},
    )


@require_role(User.Role.STUDENT)
def posting_detail(request, pk):
    posting = get_object_or_404(
        Posting.objects.open()
        .select_related("company")
        .prefetch_related("required_skills"),
        pk=pk,
    )
    profile = StudentProfile.objects.filter(user=request.user).first()
    application = (
        Application.objects.filter(student=profile, posting=posting).first()
        if profile
        else None
    )
    missing = profile_missing_items(profile) if profile else ["a student profile"]
    return render(
        request,
        "postings/student_detail.html",
        {
            "posting": posting,
            "application": application,
            "missing": missing,
            "apply_form": ApplyForm(),
        },
    )
