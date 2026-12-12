from django.urls import path

from . import views

app_name = "postings"

urlpatterns = [
    # employer
    path(
        "employer/postings/",
        views.employer_posting_list,
        name="employer_posting_list",
    ),
    path(
        "employer/postings/new/",
        views.employer_posting_create,
        name="employer_posting_create",
    ),
    path(
        "employer/postings/<int:pk>/",
        views.employer_posting_detail,
        name="employer_posting_detail",
    ),
    path(
        "employer/postings/<int:pk>/edit/",
        views.employer_posting_edit,
        name="employer_posting_edit",
    ),
    path(
        "employer/postings/<int:pk>/submit/",
        views.employer_posting_submit,
        name="employer_posting_submit",
    ),
    path(
        "employer/postings/<int:pk>/close/",
        views.employer_posting_close,
        name="employer_posting_close",
    ),
    # officer
    path(
        "officer/postings/",
        views.officer_posting_list,
        name="officer_posting_list",
    ),
    path(
        "officer/postings/<int:pk>/",
        views.officer_posting_detail,
        name="officer_posting_detail",
    ),
    path(
        "officer/postings/<int:pk>/approve/",
        views.officer_posting_approve,
        name="officer_posting_approve",
    ),
    path(
        "officer/postings/<int:pk>/reject/",
        views.officer_posting_reject,
        name="officer_posting_reject",
    ),
    # student
    path("postings/", views.browse, name="browse"),
    path("postings/<int:pk>/", views.posting_detail, name="posting_detail"),
]
