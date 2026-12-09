from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import HttpRequest
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import LoginForm, SignUpForm


def get_next_url(request: HttpRequest):
    """Return the page the user came from, but only if it is on this site."""
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return None


def signup_view(request: HttpRequest):
    if request.user.is_authenticated:
        return redirect("main:home_view")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to MovieSpace, {user.username}! Your account was created.")
            return redirect(get_next_url(request) or "main:home_view")
        messages.error(request, "Your account could not be created. Please fix the errors below.")
    else:
        form = SignUpForm()

    context = {
        "form": form,
        "next": get_next_url(request) or "",
    }
    return render(request, "accounts/signup.html", context)


def login_view(request: HttpRequest):
    if request.user.is_authenticated:
        return redirect("main:home_view")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(get_next_url(request) or "main:home_view")
        messages.error(request, "Wrong username or password. Please try again.")
    else:
        form = LoginForm(request)

    context = {
        "form": form,
        "next": get_next_url(request) or "",
    }
    return render(request, "accounts/login.html", context)


def logout_view(request: HttpRequest):
    if request.method == "POST":
        logout(request)
        messages.success(request, "You have been logged out.")
    return redirect("main:home_view")
