from django.urls import path

from . import views

app_name = "applications"

urlpatterns = [
    path("postings/<int:posting_pk>/apply/", views.apply, name="apply"),
    path(
        "student/applications/",
        views.student_application_list,
        name="student_application_list",
    ),
    path(
        "student/applications/<int:pk>/",
        views.student_application_detail,
        name="student_application_detail",
    ),
    path(
        "student/applications/<int:pk>/withdraw/",
        views.student_application_withdraw,
        name="student_application_withdraw",
    ),
    path(
        "employer/postings/<int:posting_pk>/applications/",
        views.employer_posting_applications,
        name="employer_posting_applications",
    ),
    path(
        "employer/applications/<int:pk>/",
        views.employer_application_detail,
        name="employer_application_detail",
    ),
    path(
        "employer/applications/<int:pk>/status/",
        views.employer_application_status,
        name="employer_application_status",
    ),
    path(
        "employer/applications/<int:pk>/interview/",
        views.employer_application_interview,
        name="employer_application_interview",
    ),
]
