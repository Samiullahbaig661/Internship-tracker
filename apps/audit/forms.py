from django import forms

from apps.accounts.models import User

from .models import AuditLog


class AuditFilterForm(forms.Form):
    action = forms.ChoiceField(
        required=False, widget=forms.Select(attrs={"class": "form-select"})
    )
    actor = forms.CharField(
        required=False,
        max_length=100,
        label="Actor email",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    role = forms.ChoiceField(
        required=False,
        choices=[("", "Any role")] + list(User.Role.choices),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}),
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        actions = (
            AuditLog.objects.order_by()
            .values_list("action", flat=True)
            .distinct()
            .order_by("action")
        )
        self.fields["action"].choices = [("", "Any action")] + [(a, a) for a in actions]
