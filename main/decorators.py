from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect


def admin_required(view_func):
    """Allow only admins (staff users). Visitors are sent to log in; other users see a message."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in with an admin account to do that.")
            return redirect_to_login(request.get_full_path())

        if not request.user.is_staff:
            messages.error(request, "Only admins can add, edit, or delete movies.")
            return redirect("movies:all_movies_view")

        return view_func(request, *args, **kwargs)

    return wrapper
