from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def get_next_url(request: HttpRequest):

    next_url = request.GET.get("next", "/")

    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return next_url

    return "/"


def sign_up_view(request: HttpRequest):

    if request.method == "POST":
        username = request.POST["username"].strip()

        if not username:
            messages.error(request, "Enter a username.")
        elif User.objects.filter(username__iexact=username).exists():
            messages.error(request, "This username is already taken. Try another one.")
        else:
            User.objects.create_user(
                username=username,
                password=request.POST["password"],
                email=request.POST["email"],
                first_name=request.POST["first_name"],
                last_name=request.POST["last_name"],
            )
            messages.success(request, "Your account was created. Sign in to continue.")
            return redirect("accounts:sign_in_view")

    return render(request, "accounts/signup.html")


def sign_in_view(request: HttpRequest):

    if request.method == "POST":
        user = authenticate(request, username=request.POST["username"], password=request.POST["password"])
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(get_next_url(request))
        messages.error(request, "Wrong username or password. Try again.")

    return render(request, "accounts/signin.html")


def log_out_view(request: HttpRequest):

    logout(request)
    messages.success(request, "You signed out.")

    return redirect(get_next_url(request))