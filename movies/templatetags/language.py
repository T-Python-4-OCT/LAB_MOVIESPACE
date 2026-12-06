from django import template
from django.template.defaultfilters import pluralize

from movies.localization import is_arabic, text

register = template.Library()
register.simple_tag(text, name="tr")
register.filter("ui", text)


@register.filter
def language_plural(value):
    return "" if is_arabic() else pluralize(value)
