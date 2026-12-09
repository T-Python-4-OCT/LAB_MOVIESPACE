from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect


def admin_required(redirect_to):
    """Allow a view only for admins (staff users).

    Visitors who are not logged in are sent to the login page.
    Logged-in users who are not admins are sent to `redirect_to` with a message.
    Usage: @admin_required('movies:movie_list')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Please log in as an admin to continue.')
                return redirect_to_login(request.get_full_path())
            if not request.user.is_staff:
                messages.error(request, 'Only admins can add, edit or delete movies and actors.')
                return redirect(redirect_to)
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
