import hashlib
from pathlib import Path

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Max

from apps.audit.services import record_event

from .models import CVVersion, Skill, StudentProfile
from .validators import validate_cv_file

MAX_SKILLS = 20
MAX_SKILL_LENGTH = 40
MAX_CV_VERSIONS = 10


def parse_skills(raw):
    """'Python, django ,  SQL' -> ['python', 'django', 'sql'] (lowercased, deduped, validated)."""
    names = []
    for part in (raw or "").split(","):
        name = " ".join(part.strip().lower().split())
        if not name:
            continue
        if len(name) > MAX_SKILL_LENGTH:
            raise ValidationError(
                f"Each skill must be {MAX_SKILL_LENGTH} characters or fewer."
            )
        if name not in names:
            names.append(name)
    if len(names) > MAX_SKILLS:
        raise ValidationError(f"Please list at most {MAX_SKILLS} skills.")
    return names


@transaction.atomic
def update_profile(profile, fields, skill_names, request=None):
    changed = [k for k, v in fields.items() if getattr(profile, k) != v]
    for key, value in fields.items():
        setattr(profile, key, value)
    profile.save()
    skills = [Skill.objects.get_or_create(name=n)[0] for n in skill_names]
    profile.skills.set(skills)
    record_event(
        request,
        "profile_updated",
        actor=profile.user,
        target=profile,
        metadata={"changed_fields": changed},
    )
    return profile


def current_cv(profile):
    return profile.cv_versions.first()  # Meta.ordering is -version_number


@transaction.atomic
def upload_cv(profile, uploaded_file, request=None):
    validate_cv_file(uploaded_file)
    # Serialize concurrent uploads for this profile so version numbers never collide.
    StudentProfile.objects.select_for_update().get(pk=profile.pk)
    last = profile.cv_versions.aggregate(m=Max("version_number"))["m"] or 0
    if last >= MAX_CV_VERSIONS:
        raise ValidationError(f"You can keep at most {MAX_CV_VERSIONS} CV versions.")
    digest = hashlib.sha256()
    for chunk in uploaded_file.chunks():
        digest.update(chunk)
    uploaded_file.seek(0)
    cv = CVVersion(
        profile=profile,
        version_number=last + 1,
        original_filename=Path(uploaded_file.name).name[:255],
        size_bytes=uploaded_file.size,
        sha256=digest.hexdigest(),
    )
    cv.file.save(
        "cv.pdf", uploaded_file, save=False
    )  # real path comes from cv_upload_path
    cv.save()
    record_event(
        request,
        "cv_uploaded",
        actor=profile.user,
        target=cv,
        metadata={"version": cv.version_number, "sha256": cv.sha256},
    )
    return cv


def profile_missing_items(profile):
    missing = []
    if not profile.phone:
        missing.append("phone number")
    if not profile.degree_program:
        missing.append("degree program")
    if not profile.semester:
        missing.append("semester")
    if not profile.skills.exists():
        missing.append("at least one skill")
    if current_cv(profile) is None:
        missing.append("a CV (PDF)")
    return missing


def profile_is_complete(profile):
    return not profile_missing_items(profile)


def can_view_cv(user, cv):
    """Single permission gate for CV access."""
    if not user.is_authenticated:
        return False
    if cv.profile.user_id == user.pk:
        return True
    if user.role == user.Role.OFFICER:
        return True
    if user.role == user.Role.EMPLOYER:
        from apps.applications.models import Application

        return (
            Application.objects.filter(cv_version=cv, posting__company__owner=user)
            .exclude(status=Application.Status.WITHDRAWN)
            .exists()
        )
    return False
