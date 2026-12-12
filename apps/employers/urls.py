from django.urls import path

from . import views

app_name = "employers"

urlpatterns = [
    path(
        "officer/companies/",
        views.officer_company_list,
        name="officer_company_list",
    ),
    path(
        "officer/companies/<int:pk>/",
        views.officer_company_detail,
        name="officer_company_detail",
    ),
    path(
        "officer/companies/<int:pk>/approve/",
        views.officer_company_approve,
        name="officer_company_approve",
    ),
    path(
        "officer/companies/<int:pk>/reject/",
        views.officer_company_reject,
        name="officer_company_reject",
    ),
    path("employer/company/edit/", views.company_edit, name="company_edit"),
]
