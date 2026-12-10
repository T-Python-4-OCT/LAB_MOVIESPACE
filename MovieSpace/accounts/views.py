from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from .forms import LoginForm, SignUpForm


def safe_next(request: HttpRequest) -> str:
    next_url = request.POST.get("next") or request.GET.get("next", "")
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return next_url
    return ""


def signup_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("main:home")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, _("Welcome to MovieSpace, %(name)s! Your account is ready.") % {"name": user.username})
            return redirect(safe_next(request) or "main:home")
        messages.error(request, _("Please fix the errors below."))
    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {"form": form, "next": safe_next(request)})


def login_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("main:home")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, _("Welcome back, %(name)s!") % {"name": user.username})
            return redirect(safe_next(request) or "main:home")
        messages.error(request, _("Wrong username or password. Please try again."))
    else:
        form = LoginForm(request)

    return render(request, "accounts/login.html", {"form": form, "next": safe_next(request)})


@require_POST
def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    messages.success(request, _("You have been logged out. See you soon!"))
    return redirect("main:home")
