from django.urls import path

from . import views

urlpatterns = [
    path("student/", views.student_dashboard, name="student_dashboard"),
    path("employer/", views.employer_dashboard, name="employer_dashboard"),
    path("officer/", views.officer_dashboard, name="officer_dashboard"),
    path("officer/placement/", views.placement_summary, name="placement_summary"),
    path(
        "officer/placement/export.csv",
        views.placement_export_csv,
        name="placement_export_csv",
    ),
]
