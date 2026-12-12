from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.accounts.permissions import require_role

from . import services
from .models import Notification

ALL_ROLES = (User.Role.STUDENT, User.Role.EMPLOYER, User.Role.OFFICER)


@require_role(*ALL_ROLES)
def notification_list(request):
    unread_only = request.GET.get("filter") == "unread"
    qs = Notification.objects.filter(recipient=request.user)
    if unread_only:
        qs = qs.filter(is_read=False)
    page = Paginator(qs, 20).get_page(request.GET.get("page"))
    return render(
        request,
        "notifications/list.html",
        {
            "page": page,
            "unread_only": unread_only,
            "querystring": "filter=unread" if unread_only else "",
        },
    )


@require_role(*ALL_ROLES)
@require_POST
def notification_open(request, pk):
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=["is_read"])
    return redirect(notification.url or "notifications:list")


@require_role(*ALL_ROLES)
@require_POST
def notification_read_all(request):
    services.mark_all_read(request.user)
    return redirect("notifications:list")


@require_role(*ALL_ROLES)
def notification_unread_count(request):
    return JsonResponse({"unread": services.unread_count(request.user)})
