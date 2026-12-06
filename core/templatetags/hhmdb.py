from django import template
from django.utils.timesince import timesince

register = template.Library()


@register.filter
def ago(value):
    """'2 hours ago' instead of Django's longer '2 hours, 5 minutes'."""
    if not value:
        return ""
    text = timesince(value, depth=1)
    return "just now" if text.startswith("0\xa0minutes") else f"{text} ago"


@register.filter
def initials(name):
    """'Tom Hanks' -> 'TH' (shown when a person has no photo)."""
    parts = [p for p in str(name).replace("&", " ").split() if p[:1].isalpha()]
    if not parts:
        return "?"
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()
