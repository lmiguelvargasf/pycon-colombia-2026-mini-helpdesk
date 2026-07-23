"""Display-only template filters for the tickets UI."""
from django import template
from django.utils.timesince import timesince

register = template.Library()


@register.filter
def age(value):
    """Return a compact relative age like "2 hours" instead of "2 hours, 27 minutes"."""
    if not value:
        return ""
    return timesince(value).split(",")[0]
