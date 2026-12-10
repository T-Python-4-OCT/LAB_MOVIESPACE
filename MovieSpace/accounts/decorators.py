from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect
from django.urls import reverse


def staff_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(
                request.get_full_path(), login_url=reverse("login")
            )
        if not request.user.is_active or not (
            request.user.is_staff or request.user.is_superuser
        ):
            messages.error(request, "Staff access is required to manage site content.")
            return redirect("home")
        return view_func(request, *args, **kwargs)

    return _wrapped_view
