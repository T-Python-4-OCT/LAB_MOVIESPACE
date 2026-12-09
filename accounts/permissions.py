from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def is_movie_admin(user):
    return bool(user.is_authenticated and user.is_active and (user.is_staff or user.is_superuser))


def movie_admin_required(view):
    """Redirect visitors to login and reject signed-in non-admins on the server."""
    @login_required
    @wraps(view)
    def protected(request, *args, **kwargs):
        if not is_movie_admin(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return protected
