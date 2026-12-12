from django.core.paginator import Paginator
from django.shortcuts import render

from apps.accounts.models import User
from apps.accounts.permissions import require_role

from .forms import AuditFilterForm
from .models import AuditLog


@require_role(User.Role.OFFICER)
def log_list(request):
    form = AuditFilterForm(request.GET or None)
    qs = AuditLog.objects.select_related("actor").order_by("-created_at", "-pk")
    if form.is_bound and form.is_valid():
        data = form.cleaned_data
        if data["action"]:
            qs = qs.filter(action=data["action"])
        if data["actor"]:
            qs = qs.filter(actor__email__icontains=data["actor"])
        if data["role"]:
            qs = qs.filter(actor_role=data["role"])
        if data["date_from"]:
            qs = qs.filter(created_at__date__gte=data["date_from"])
        if data["date_to"]:
            qs = qs.filter(created_at__date__lte=data["date_to"])
    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(
        request,
        "audit/list.html",
        {"form": form, "page": page, "querystring": query.urlencode()},
    )
