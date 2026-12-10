"""The groups of the Authorization lab and their permissions ("app_label.codename").

* Editors    -> read, add, change and delete movies and actors only.
* Moderators -> delete reviews (comments) only. No change_review: they cannot edit a review.
* Viewer     -> read movies only (every new sign-up).

The database groups are created / updated by accounts/migrations/0003 and 0004.
Change them later from Django admin -> Groups; ensure_groups() only creates a group if it is missing.
"""
from django.contrib.auth.models import Group, Permission
from django.db.models import Q

from core.permissions import EDITORS_GROUP, MODERATORS_GROUP, VIEWERS_GROUP

GROUP_PERMISSIONS = {
    EDITORS_GROUP: [
        "movies.view_movie", "movies.add_movie", "movies.change_movie", "movies.delete_movie",
        "actors.view_actor", "actors.add_actor", "actors.change_actor", "actors.delete_actor",
    ],
    MODERATORS_GROUP: ["reviews.delete_review"],
    VIEWERS_GROUP: ["movies.view_movie"],
}


def permissions_for(names):
    """Permission objects for a list like ["movies.add_movie", "reviews.delete_review"]."""
    query = Q(pk__in=[])
    for name in names:
        app_label, codename = name.split(".")
        query |= Q(content_type__app_label=app_label, codename=codename)
    return Permission.objects.filter(query)


def ensure_groups():
    """Create the Editors, Moderators and Viewer groups with their permissions if they are missing."""
    groups = {}
    for name, perms in GROUP_PERMISSIONS.items():
        group, created = Group.objects.get_or_create(name=name)
        if created:
            group.permissions.set(permissions_for(perms))
        groups[name] = group
    return groups


def make_viewer(user):
    """New sign-ups always become Viewers: they cannot choose their own permissions."""
    user.groups.add(ensure_groups()[VIEWERS_GROUP])
