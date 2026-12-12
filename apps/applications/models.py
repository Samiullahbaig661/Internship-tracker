from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.postings.models import Posting
from apps.students.models import CVVersion, StudentProfile

IMMUTABLE_FIELDS = (
    "student_id",
    "posting_id",
    "cv_version_id",
    "cover_note",
    "snapshot",
)
IMMUTABLE_NAMES = {"student", "posting", "cv_version", "cover_note", "snapshot"}


class Application(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Submitted"
        UNDER_REVIEW = "UNDER_REVIEW", "Under review"
        SHORTLISTED = "SHORTLISTED", "Shortlisted"
        INTERVIEW_SCHEDULED = "INTERVIEW_SCHEDULED", "Interview scheduled"
        SELECTED = "SELECTED", "Selected"
        REJECTED = "REJECTED", "Rejected"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"

    student = models.ForeignKey(
        StudentProfile, on_delete=models.PROTECT, related_name="applications"
    )
    posting = models.ForeignKey(
        Posting, on_delete=models.PROTECT, related_name="applications"
    )
    cv_version = models.ForeignKey(
        CVVersion, on_delete=models.PROTECT, related_name="applications"
    )
    cover_note = models.TextField(max_length=1000, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.SUBMITTED
    )
    snapshot = models.JSONField()
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-applied_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "posting"],
                name="uniq_application_per_student_posting",
            )
        ]
        indexes = [
            models.Index(fields=["posting", "status"], name="app_posting_status_idx")
        ]

    def __str__(self):
        return f"{self.student.student_id} -> {self.posting_id} ({self.status})"

    def save(self, *args, **kwargs):
        update_fields = kwargs.get("update_fields")
        guarded = update_fields is None or IMMUTABLE_NAMES & set(update_fields)
        if guarded and not self._state.adding:
            stored = (
                Application.objects.filter(pk=self.pk).values(*IMMUTABLE_FIELDS).first()
            )
            if stored is not None and any(
                stored[f] != getattr(self, f) for f in IMMUTABLE_FIELDS
            ):
                raise ValidationError(
                    "Submitted application details cannot be changed."
                )
        return super().save(*args, **kwargs)


class ApplicationStatusHistory(models.Model):
    application = models.ForeignKey(
        Application, on_delete=models.PROTECT, related_name="history"
    )
    from_status = models.CharField(max_length=20, blank=True)
    to_status = models.CharField(max_length=20)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    note = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "pk"]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Status history cannot be changed.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Status history cannot be deleted.")


class Interview(models.Model):
    class Mode(models.TextChoices):
        ONSITE = "ONSITE", "On-site"
        ONLINE = "ONLINE", "Online"
        PHONE = "PHONE", "Phone"

    application = models.ForeignKey(
        Application, on_delete=models.PROTECT, related_name="interviews"
    )
    scheduled_at = models.DateTimeField()
    mode = models.CharField(max_length=10, choices=Mode.choices)
    location_or_link = models.CharField(max_length=255)
    notes = models.CharField(max_length=500, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]  # first() is the current interview
