from django.urls import path

from . import views

app_name = "audit"

urlpatterns = [path("officer/audit/", views.log_list, name="log_list")]
