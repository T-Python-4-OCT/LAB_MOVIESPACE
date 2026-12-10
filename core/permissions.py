"""Authorization with Django's built-in permissions and groups (Authorization & Permissions lab).

Django creates 4 permissions for every model: view_<model>, add_<model>, change_<model>, delete_<model>.
For example movies.Movie has:  movies.view_movie · movies.add_movie · movies.change_movie · movies.delete_movie

Who has them (see accounts/roles.py):
* Admin      -> the superuser: has every permission automatically.
* Editors    -> group "Editors": view + add + change + delete on movies and actors only.
* Moderators -> group "Moderators": delete reviews (comments) only — no change_review, so they cannot edit them.
* Viewer     -> group "Viewer": view movies only. Everyone who signs up joins this group.
* Any user can also get single permissions directly (Django admin -> Users -> "User permissions").

Views check with request.user.has_perm("app_label.codename"); templates check with {% if perms.movies.add_movie %}.
"""
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

# Account types shown in the header badge
ADMIN, EDITOR, MODERATOR, VIEWER = "Admin", "Editor", "Moderator", "Viewer"

# Group names in the database (Django admin -> Groups)
EDITORS_GROUP, MODERATORS_GROUP, VIEWERS_GROUP = "Editors", "Moderators", "Viewer"


def deny(request):
    """Refuse a protected page: a signed-out visitor goes to the login page, a signed-in user gets the 403 page."""
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())
    raise PermissionDenied("You don't have permission to do this.")


def user_role(user):
    """The account type shown next to the username: Admin, Editor, Moderator or Viewer."""
    if not user.is_authenticated:
        return ""
    if user.is_superuser or user.is_staff:
        return ADMIN
    groups = set(user.groups.values_list("name", flat=True))
    if EDITORS_GROUP in groups:
        return EDITOR
    if MODERATORS_GROUP in groups:
        return MODERATOR
    if VIEWERS_GROUP in groups:
        return VIEWER
    return "Member"
