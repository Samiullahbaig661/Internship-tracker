from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.employers.models import Company
from apps.students.models import Skill


class PostingQuerySet(models.QuerySet):
    def open(self):
        return self.filter(status=Posting.Status.APPROVED, deadline__gt=timezone.now())


class Posting(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PENDING_APPROVAL = "PENDING_APPROVAL", "Pending approval"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        CLOSED = "CLOSED", "Closed"

    class WorkMode(models.TextChoices):
        ONSITE = "ONSITE", "On-site"
        REMOTE = "REMOTE", "Remote"
        HYBRID = "HYBRID", "Hybrid"

    company = models.ForeignKey(
        Company, on_delete=models.PROTECT, related_name="postings"
    )
    title = models.CharField(max_length=150)
    description = models.TextField(max_length=5000)
    location = models.CharField(max_length=160)
    work_mode = models.CharField(max_length=10, choices=WorkMode.choices)
    duration_weeks = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(52)]
    )
    stipend = models.PositiveIntegerField(
        null=True, blank=True, help_text="PKR per month"
    )
    positions = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    required_skills = models.ManyToManyField(Skill, blank=True, related_name="postings")
    deadline = models.DateTimeField()
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_postings",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = PostingQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["status", "deadline"], name="posting_status_deadline_idx"
            )
        ]

    def __str__(self):
        return f"{self.title} ({self.company.name})"

    @property
    def is_open(self):
        return self.status == self.Status.APPROVED and self.deadline > timezone.now()
