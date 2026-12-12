from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

from .storage import PrivateStorage

PHONE_VALIDATOR = RegexValidator(r"^\+?[0-9\- ]{10,15}$", "Enter a valid phone number.")


class Skill(models.Model):
    name = models.CharField(max_length=40, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    student_id = models.CharField(
        max_length=20,
        unique=True,
        validators=[
            RegexValidator(
                regex=settings.STUDENT_ID_REGEX,
                message="Enter a student ID in the format 02-131232-045.",
            )
        ],
    )
    phone = models.CharField(max_length=20, blank=True, validators=[PHONE_VALIDATOR])
    degree_program = models.CharField(max_length=100, blank=True)
    semester = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(8)],
    )
    cgpa = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(4)],
    )
    bio = models.TextField(max_length=1000, blank=True)
    skills = models.ManyToManyField(Skill, blank=True, related_name="profiles")

    def __str__(self):
        return f"{self.user.full_name} ({self.student_id})"


def cv_upload_path(instance, filename):
    return f"cv/{instance.profile_id}/v{instance.version_number}.pdf"


class CVVersion(models.Model):
    profile = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name="cv_versions"
    )
    version_number = models.PositiveIntegerField()
    file = models.FileField(upload_to=cv_upload_path, storage=PrivateStorage())
    original_filename = models.CharField(max_length=255)
    size_bytes = models.PositiveIntegerField()
    sha256 = models.CharField(max_length=64)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["profile", "version_number"],
                name="uniq_cv_version_per_profile",
            ),
        ]

    def __str__(self):
        return f"{self.profile.student_id} v{self.version_number}"
