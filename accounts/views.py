from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib import messages
from django.contrib.auth import authenticate, login , logout
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import SignUpForm


def get_next_url(request: HttpRequest):
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return None


def sign_up(request: HttpRequest):
    if request.user.is_authenticated:
        return redirect("main:home")

    next_url = get_next_url(request)

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to MovieSpace, {user.username}!")
            return redirect(next_url or "main:home")
        messages.error(request, "Your account wasn't created. Check the fields below.")
    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {
        "form": form,
        "next": next_url or "",
    })


def log_in(request: HttpRequest):
    if request.user.is_authenticated:
        return redirect("main:home")

    next_url = get_next_url(request)
    username = ""
    has_error = False

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(next_url or "main:home")

        has_error = True
        messages.error(request, "Wrong username or password.")

    return render(request, "accounts/login.html", {
        "username": username,
        "has_error": has_error,
        "next": next_url or "",
    })



def log_out(request: HttpRequest):
    if request.method == "POST":
        logout(request)
        messages.success(request, "You've been logged out.")
    return redirect("main:home")