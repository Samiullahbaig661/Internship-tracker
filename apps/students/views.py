from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import ValidationError
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.accounts.permissions import require_role
from apps.audit.services import record_event

from . import services
from .forms import CVUploadForm, ProfileForm
from .models import CVVersion, StudentProfile


@require_role(User.Role.STUDENT)
def student_profile(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        fields = {k: form.cleaned_data[k] for k in ProfileForm.Meta.fields}
        services.update_profile(
            profile, fields, form.cleaned_data["skills_text"], request
        )
        messages.success(request, "Profile saved.")
        return redirect("student_profile")
    return render(
        request,
        "students/profile.html",
        {
            "form": form,
            "profile": profile,
            "cv_versions": profile.cv_versions.all(),
            "cv_form": CVUploadForm(),
            "missing": services.profile_missing_items(profile),
        },
    )


@require_role(User.Role.STUDENT)
@require_POST
def cv_upload(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    form = CVUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        messages.error(request, "Please choose a PDF file.")
    else:
        try:
            cv = services.upload_cv(profile, form.cleaned_data["file"], request)
            messages.success(request, f"CV uploaded as version {cv.version_number}.")
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
    return redirect("student_profile")


def cv_download(request, pk):
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())
    cv = get_object_or_404(CVVersion.objects.select_related("profile__user"), pk=pk)
    if not services.can_view_cv(request.user, cv):
        record_event(request, "cv_access_denied", target=cv)
        raise Http404  # 404 not 403, so ids cannot be probed
    if cv.profile.user_id != request.user.pk:
        record_event(request, "cv_downloaded", target=cv)
    try:
        handle = cv.file.open("rb")
    except FileNotFoundError:
        raise Http404
    return FileResponse(
        handle,
        as_attachment=True,
        filename=cv.original_filename,
        content_type="application/pdf",
    )
