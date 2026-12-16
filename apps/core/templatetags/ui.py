from django import template

from apps.applications.models import Application
from apps.postings.models import Posting

register = template.Library()

_LABELS = {
    **dict(Application.Status.choices),
    **dict(Posting.Status.choices),
}


@register.filter
def human_status(value):
    if not value:
        return ""
    return _LABELS.get(value, str(value).replace("_", " ").capitalize())
