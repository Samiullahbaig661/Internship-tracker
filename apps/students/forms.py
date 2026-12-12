from django import forms
from django.core.exceptions import ValidationError

from .models import StudentProfile
from .services import parse_skills


class ProfileForm(forms.ModelForm):
    skills_text = forms.CharField(
        label="Skills",
        required=False,
        help_text="Comma-separated, e.g. python, django, sql",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = StudentProfile
        fields = ["phone", "degree_program", "semester", "cgpa", "bio"]
        widgets = {
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "degree_program": forms.TextInput(attrs={"class": "form-control"}),
            "semester": forms.NumberInput(
                attrs={"class": "form-control", "min": 1, "max": 8}
            ),
            "cgpa": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": 0, "max": 4}
            ),
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["skills_text"].initial = ", ".join(
                self.instance.skills.values_list("name", flat=True)
            )

    def clean_skills_text(self):
        try:
            return parse_skills(self.cleaned_data.get("skills_text", ""))
        except ValidationError as exc:
            raise forms.ValidationError(exc.messages)


class CVUploadForm(forms.Form):
    file = forms.FileField(
        widget=forms.ClearableFileInput(
            attrs={"class": "form-control", "accept": "application/pdf"}
        )
    )
