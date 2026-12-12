import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.students import services
from apps.students.models import CVVersion, StudentProfile
from apps.students.validators import MAX_CV_BYTES

pytestmark = pytest.mark.django_db
PW = "Str0ng-pass-123"


@pytest.fixture(autouse=True)
def private_media(settings, tmp_path):
    settings.PRIVATE_MEDIA_ROOT = tmp_path


def make_user(email, role):
    return User.objects.create_user(
        email=email, password=PW, full_name="Test User", role=role
    )


def make_student(email="s1@example.com", student_id="23-123456-001"):
    user = make_user(email, User.Role.STUDENT)
    profile, _ = StudentProfile.objects.get_or_create(
        user=user, defaults={"student_id": student_id}
    )
    return profile


def pdf(name="cv.pdf", extra=100):
    return SimpleUploadedFile(
        name, b"%PDF-1.4\n" + b"0" * extra, content_type="application/pdf"
    )


COMPLETE = {
    "phone": "0300-1234567",
    "degree_program": "BSE",
    "semester": 5,
    "cgpa": None,
    "bio": "",
}


def test_parse_skills_normalizes_and_dedupes():
    assert services.parse_skills(" Python, django ,PYTHON,  SQL  ,") == [
        "python",
        "django",
        "sql",
    ]


def test_parse_skills_limits():
    with pytest.raises(ValidationError):
        services.parse_skills(",".join(f"s{i}" for i in range(21)))
    with pytest.raises(ValidationError):
        services.parse_skills("x" * 41)


def test_update_profile_sets_fields_skills_and_audits():
    p = make_student()
    services.update_profile(p, COMPLETE, ["python", "sql"])
    p.refresh_from_db()
    assert p.phone == "0300-1234567" and p.semester == 5
    assert set(p.skills.values_list("name", flat=True)) == {"python", "sql"}
    assert AuditLog.objects.filter(action="profile_updated").exists()


def test_upload_cv_increments_versions_and_hashes():
    p = make_student()
    v1 = services.upload_cv(p, pdf())
    v2 = services.upload_cv(p, pdf(extra=200))
    assert (v1.version_number, v2.version_number) == (1, 2)
    assert v1.sha256 != v2.sha256 and len(v1.sha256) == 64
    assert services.current_cv(p) == v2
    assert AuditLog.objects.filter(action="cv_uploaded").count() == 2


def test_upload_rejects_spoofed_pdf():
    p = make_student()
    fake = SimpleUploadedFile(
        "cv.pdf", b"just some text", content_type="application/pdf"
    )
    with pytest.raises(ValidationError):
        services.upload_cv(p, fake)
    assert not CVVersion.objects.exists()


def test_upload_rejects_oversize():
    p = make_student()
    big = SimpleUploadedFile(
        "cv.pdf", b"%PDF-" + b"0" * MAX_CV_BYTES, content_type="application/pdf"
    )
    with pytest.raises(ValidationError):
        services.upload_cv(p, big)


def test_cv_version_cap():
    p = make_student()
    for _ in range(services.MAX_CV_VERSIONS):
        services.upload_cv(p, pdf())
    with pytest.raises(ValidationError):
        services.upload_cv(p, pdf())


def test_completeness_matrix():
    p = make_student()
    assert not services.profile_is_complete(p)
    services.update_profile(p, COMPLETE, ["python"])
    assert services.profile_missing_items(p) == ["a CV (PDF)"]
    services.upload_cv(p, pdf())
    assert services.profile_is_complete(p)


def test_owner_can_download(client):
    p = make_student()
    cv = services.upload_cv(p, pdf())
    client.force_login(p.user)
    resp = client.get(reverse("cv_download", args=[cv.pk]))
    assert resp.status_code == 200
    assert b"".join(resp.streaming_content).startswith(b"%PDF-")


def test_other_student_gets_404_and_audit(client):
    owner = make_student()
    cv = services.upload_cv(owner, pdf())
    intruder = make_student("s2@example.com", "23-123456-002")
    client.force_login(intruder.user)
    assert client.get(reverse("cv_download", args=[cv.pk])).status_code == 404
    assert AuditLog.objects.filter(action="cv_access_denied").exists()


def test_officer_can_download_and_is_audited(client):
    owner = make_student()
    cv = services.upload_cv(owner, pdf())
    client.force_login(make_user("o@example.com", User.Role.OFFICER))
    assert client.get(reverse("cv_download", args=[cv.pk])).status_code == 200
    assert AuditLog.objects.filter(action="cv_downloaded").exists()


def test_employer_and_anonymous_cannot_download(client):
    owner = make_student()
    cv = services.upload_cv(owner, pdf())
    assert (
        client.get(reverse("cv_download", args=[cv.pk])).status_code == 302
    )  # login redirect
    client.force_login(make_user("e@example.com", User.Role.EMPLOYER))
    assert client.get(reverse("cv_download", args=[cv.pk])).status_code == 404


def test_profile_view_saves_and_upload_view(client):
    p = make_student()
    client.force_login(p.user)
    resp = client.post(
        reverse("student_profile"),
        {
            "phone": "0300-1234567",
            "degree_program": "BSE",
            "semester": 5,
            "cgpa": "3.25",
            "bio": "Hi",
            "skills_text": "Python, SQL",
        },
    )
    assert resp.status_code == 302
    p.refresh_from_db()
    assert p.skills.count() == 2
    resp = client.post(reverse("cv_upload"), {"file": pdf()})
    assert resp.status_code == 302 and p.cv_versions.count() == 1


def test_profile_pages_are_student_only(client):
    client.force_login(make_user("e2@example.com", User.Role.EMPLOYER))
    assert client.get(reverse("student_profile")).status_code == 403


def test_invalid_cgpa_rejected(client):
    p = make_student()
    client.force_login(p.user)
    resp = client.post(
        reverse("student_profile"),
        {
            "phone": "0300-1234567",
            "degree_program": "BSE",
            "semester": 5,
            "cgpa": "4.50",
            "bio": "",
            "skills_text": "",
        },
    )
    assert resp.status_code == 200  # form re-rendered with errors
