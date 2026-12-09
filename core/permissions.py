"""Who may change the catalogue.

Adding, editing and deleting movies (and their gallery, cast and the actors list) is for the Admin only:
a user with is_staff (or a superuser). Create one with `python manage.py createsuperuser`.
* A visitor who is not signed in is sent to the login page (and back here afterwards).
* A signed-in regular user gets a 403 "admins only" page.
"""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def is_admin(user):
    return user.is_authenticated and user.is_active and (user.is_staff or user.is_superuser)


def admin_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not is_admin(request.user):
            raise PermissionDenied("Only the site admin can add, edit or delete.")
        return view(request, *args, **kwargs)
    return wrapper
