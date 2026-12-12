from django.core.exceptions import ValidationError

MAX_CV_BYTES = 5 * 1024 * 1024


def validate_cv_file(uploaded_file):
    if uploaded_file.size > MAX_CV_BYTES:
        raise ValidationError("CV must be 5 MB or smaller.")
    head = uploaded_file.read(5)
    uploaded_file.seek(0)
    if head != b"%PDF-":
        raise ValidationError("CV must be a valid PDF file.")
