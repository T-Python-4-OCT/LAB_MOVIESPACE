from urllib.parse import urlsplit

from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST, require_http_methods

from movies.localization import text
from .forms import LoginForm, RegistrationForm


def next_page(request):
    destination = request.POST.get("next", request.GET.get("next", ""))
    auth_pages = {reverse(name) for name in ("login", "register", "logout")}
    if (url_has_allowed_host_and_scheme(destination, {request.get_host()}, require_https=request.is_secure())
            and urlsplit(destination).path not in auth_pages):
        return destination
    return reverse("home")


@sensitive_post_parameters("password1", "password2")
@never_cache
@require_http_methods(["GET", "POST"])
def register(request):
    destination = next_page(request)
    if request.user.is_authenticated:
        return redirect(destination)
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, text("Your account is ready. Welcome to MovieSpace."))
        return redirect(destination)
    return render(request, "accounts/auth.html", {"form": form, "registering": True, "next": destination})


@sensitive_post_parameters("password")
@never_cache
@require_http_methods(["GET", "POST"])
def sign_in(request):
    destination = next_page(request)
    if request.user.is_authenticated:
        return redirect(destination)
    form = LoginForm(request, data=request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        messages.success(request, text("Welcome back. You are now signed in."))
        return redirect(destination)
    return render(request, "accounts/auth.html", {"form": form, "registering": False, "next": destination})


@require_POST
def sign_out(request):
    logout(request)
    messages.success(request, text("You have signed out."))
    return redirect("home")
