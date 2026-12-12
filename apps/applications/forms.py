from django import forms
from django.utils import timezone

from apps.postings.forms import DT_FORMAT

from .models import Interview
from .services import EMPLOYER_ACTIONS


class ApplyForm(forms.Form):
    cover_note = forms.CharField(
        required=False,
        max_length=1000,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 4}),
    )


class StatusForm(forms.Form):
    to_status = forms.ChoiceField(
        choices=[(s.value, s.label) for s in EMPLOYER_ACTIONS]
    )
    note = forms.CharField(required=False, max_length=500)


class InterviewForm(forms.Form):
    scheduled_at = forms.DateTimeField(
        input_formats=[DT_FORMAT],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local", "class": "form-control"},
            format=DT_FORMAT,
        ),
    )
    mode = forms.ChoiceField(
        choices=Interview.Mode.choices,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    location_or_link = forms.CharField(
        max_length=255,
        label="Location or meeting link",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    notes = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}),
    )

    def clean_scheduled_at(self):
        value = self.cleaned_data["scheduled_at"]
        if value <= timezone.now():
            raise forms.ValidationError("The interview must be in the future.")
        return value
