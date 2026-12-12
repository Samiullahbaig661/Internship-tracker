from django.contrib import admin
from django.urls import include, path

from apps.core.views import home

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("", include("apps.accounts.urls")),
    path("", include("apps.students.urls")),
    path("", include("apps.employers.urls")),
    path("", include("apps.postings.urls")),
    path("", include("apps.applications.urls")),
    path("", include("apps.notifications.urls")),
    path("", include("apps.dashboards.urls")),
    path("", include("apps.audit.urls")),
]

handler403 = "apps.accounts.views.forbidden"
handler404 = "apps.accounts.views.not_found"
handler500 = "apps.accounts.views.server_error"
