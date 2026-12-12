from django import forms

from .models import Company


class CompanyForm(forms.ModelForm):
    website = forms.URLField(required=False, assume_scheme="https")

    class Meta:
        model = Company
        fields = [
            "name",
            "industry",
            "website",
            "description",
            "location",
            "contact_person",
            "contact_phone",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class RejectionForm(forms.Form):
    reason = forms.CharField(
        min_length=10,
        max_length=500,
        widget=forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
    )
