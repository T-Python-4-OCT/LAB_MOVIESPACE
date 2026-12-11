from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect


def permission_required(perm, redirect_to):
    """Allow a view only for users who have the permission `perm`.

    Like Django's own @permission_required, but friendlier:
    - Visitors who are not logged in are sent to the login page.
    - Logged-in users without the permission go back to `redirect_to` with a message
      (instead of a bare "403 Forbidden" page).
    Superusers (admins) have every permission automatically.
    Usage: @permission_required('movies.add_movie', 'movies:movie_list')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Please log in to continue.')
                return redirect_to_login(request.get_full_path())
            if not request.user.has_perm(perm):
                messages.error(request, "You don't have permission to do that.")
                return redirect(redirect_to)
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def admin_only(view_func):
    """Allow a view only for superusers (the site admins)."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to continue.')
            return redirect_to_login(request.get_full_path())
        if not request.user.is_superuser:
            messages.error(request, 'Only admins can manage the team.')
            return redirect('main:home')
        return view_func(request, *args, **kwargs)
    return wrapper
