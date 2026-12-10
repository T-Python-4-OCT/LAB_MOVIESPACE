from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect
from django.utils.translation import gettext as _


def permission_needed(perm, fallback):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.info(request, _("Please log in to continue."))
                return redirect_to_login(request.get_full_path())
            if not request.user.has_perm(perm):
                messages.error(request, _("You don’t have permission to do that."))
                return redirect(fallback)
            return view(request, *args, **kwargs)
        return wrapper
    return decorator
