from django import forms

from .models import Company


class CompanyForm(forms.ModelForm):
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
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
    )
