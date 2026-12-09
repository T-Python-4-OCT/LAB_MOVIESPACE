from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme


def safe_next(request: HttpRequest):

    next_url = request.GET.get("next", "/")
    if next_url.startswith("/accounts/"):
        return "/"
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return "/"


def sign_up(request: HttpRequest):

    if request.method == "POST":

        try:
            new_user = User.objects.create_user(
                username=request.POST["username"],
                password=request.POST["password"],
                email=request.POST["email"],
                first_name=request.POST["first_name"],
                last_name=request.POST["last_name"],
            )
            new_user.save()
            messages.success(request, "Registered user successfully", "alert-success")
            return redirect("accounts:sign_in")
        except Exception:
            messages.error(request, "Could not register. The username may already be taken.", "alert-danger")

    return render(request, "accounts/signup.html")


def sign_in(request: HttpRequest):

    if request.method == "POST":

        user = authenticate(
            request,
            username=request.POST.get("username", ""),
            password=request.POST.get("password", ""),
        )
        if user:

            login(request, user)
            messages.success(request, "Logged in successfully", "alert-success")
            return redirect(safe_next(request))
        else:
            messages.error(request, "Please try again. Your credentials are wrong", "alert-danger")

    return render(request, "accounts/signin.html")


def log_out(request: HttpRequest):

    logout(request)
    messages.success(request, "Logged out successfully", "alert-warning")

    return redirect(safe_next(request))