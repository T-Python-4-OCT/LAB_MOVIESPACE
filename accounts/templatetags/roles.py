from django import template

register = template.Library()

# Group name -> label shown on the site
ROLE_LABELS = {'Editors': 'Editor', 'Moderators': 'Moderator'}


@register.filter
def role(user):
    """The user's role label: Admin, Editor, Moderator, or '' for normal users.

    Use: {% load roles %} ... {{ user|role }}
    """
    if not user.is_authenticated:
        return ''
    if user.is_superuser:
        return 'Admin'
    names = user.groups.values_list('name', flat=True)
    return ' / '.join(label for group, label in ROLE_LABELS.items() if group in names)
