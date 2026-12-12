from django.urls import path

from . import views

urlpatterns = [
    path("student/profile/", views.student_profile, name="student_profile"),
    path("student/cv/upload/", views.cv_upload, name="cv_upload"),
    path("student/cv/<int:pk>/download/", views.cv_download, name="cv_download"),
]
