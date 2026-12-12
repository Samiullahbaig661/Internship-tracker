from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.students.services import parse_skills

from .models import Posting

DT_FORMAT = "%Y-%m-%dT%H:%M"


class PostingForm(forms.ModelForm):
    deadline = forms.DateTimeField(
        input_formats=[DT_FORMAT],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local", "class": "form-control"},
            format=DT_FORMAT,
        ),
    )
    skills_text = forms.CharField(
        label="Required skills",
        required=False,
        help_text="Comma-separated, e.g. python, django, sql",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = Posting
        fields = [
            "title",
            "description",
            "location",
            "work_mode",
            "duration_weeks",
            "stipend",
            "positions",
            "deadline",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "work_mode": forms.Select(attrs={"class": "form-select"}),
            "duration_weeks": forms.NumberInput(
                attrs={"class": "form-control", "min": 1, "max": 52}
            ),
            "stipend": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "positions": forms.NumberInput(
                attrs={"class": "form-control", "min": 1, "max": 100}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["skills_text"].initial = ", ".join(
                self.instance.required_skills.values_list("name", flat=True)
            )

    def clean_deadline(self):
        value = self.cleaned_data["deadline"]
        if (
            "deadline" in self.changed_data or not self.instance.pk
        ) and value <= timezone.now():
            raise forms.ValidationError("The deadline must be in the future.")
        return value

    def clean_skills_text(self):
        try:
            return parse_skills(self.cleaned_data.get("skills_text", ""))
        except ValidationError as exc:
            raise forms.ValidationError(exc.messages)


class SearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        max_length=100,
        label="Search",
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Title, company or keyword"}
        ),
    )
    location = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    work_mode = forms.ChoiceField(
        required=False,
        choices=[("", "Any mode")] + list(Posting.WorkMode.choices),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    skill = forms.CharField(
        required=False,
        max_length=40,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
