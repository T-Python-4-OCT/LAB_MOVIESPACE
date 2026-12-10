from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect
from django.utils.translation import gettext as _


def admin_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, _("Please log in with an admin account to continue."))
            return redirect_to_login(request.get_full_path())
        if not request.user.is_staff:
            messages.error(request, _("Only admins can add, edit or delete movies."))
            return redirect("movies:movie_list")
        return view(request, *args, **kwargs)
    return wrapper
