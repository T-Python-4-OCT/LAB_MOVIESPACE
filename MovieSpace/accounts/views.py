from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib import messages
from django.db import IntegrityError, transaction
from .models import Profile


def get_next_url(request: HttpRequest):

    next_url = request.GET.get("next", "/")

    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return next_url

    return "/"


def sign_up_view(request: HttpRequest):

    if request.user.is_authenticated:
        return redirect("main:home_view")

    if request.method == "POST":
        username = request.POST["username"].strip()
        email = request.POST["email"].strip()

        try:
            validate_password(request.POST["password"], user=User(username=username, email=email))
            password_errors = []
        except ValidationError as error:
            password_errors = error.messages

        if not username:
            messages.error(request, "Enter a username.")
        elif User.objects.filter(username__iexact=username).exists():
            messages.error(request, "This username is already taken. Try another one.")
        elif not email:
            messages.error(request, "Enter an email.")
        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, "This email is already registered. Try another one.")
        elif password_errors:
            for password_error in password_errors:
                messages.error(request, password_error)
        else:
            try:
                with transaction.atomic():
                    new_user = User.objects.create_user(
                        username=username,
                        password=request.POST["password"],
                        email=email,
                        first_name=request.POST["first_name"],
                        last_name=request.POST["last_name"],
                    )

                    profile = Profile(
                        user=new_user,
                        about=request.POST["about"],
                        x_link=request.POST["x_link"],
                        avatar=request.FILES.get("avatar", Profile.avatar.field.get_default()),
                    )
                    profile.save()

                messages.success(request, "Your account was created. Sign in to continue.")
                return redirect("accounts:sign_in_view")

            except IntegrityError:
                messages.error(request, "This username is already taken. Try another one.")
            except Exception:
                messages.error(request, "Your account was not created. Try again.")

    return render(request, "accounts/signup.html")


def sign_in_view(request: HttpRequest):

    if request.user.is_authenticated:
        return redirect("main:home_view")

    if request.method == "POST":
        user = authenticate(request, username=request.POST["username"], password=request.POST["password"])
        if user:
            login(request, user)
            if not Profile.objects.filter(user=user).exists():
                Profile(user=user).save()
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(get_next_url(request))
        messages.error(request, "Wrong username or password. Try again.")

    return render(request, "accounts/signin.html")


def log_out_view(request: HttpRequest):

    logout(request)
    messages.success(request, "You signed out.")

    return redirect(get_next_url(request))


def update_profile_view(request: HttpRequest):

    if not request.user.is_authenticated:
        messages.warning(request, "Sign in to edit your profile.")
        return redirect("accounts:sign_in_view")

    if request.method == "POST":
        email = request.POST["email"].strip()

        if not email:
            messages.error(request, "Enter an email.")
        elif User.objects.filter(email__iexact=email).exclude(pk=request.user.pk).exists():
            messages.error(request, "This email is already registered. Try another one.")
        else:
            try:
                with transaction.atomic():
                    user: User = request.user
                    user.first_name = request.POST["first_name"]
                    user.last_name = request.POST["last_name"]
                    user.email = email
                    user.save()

                    profile: Profile = user.profile
                    profile.about = request.POST["about"]
                    profile.x_link = request.POST["x_link"]
                    if "avatar" in request.FILES:
                        profile.avatar = request.FILES["avatar"]
                    profile.save()

                messages.success(request, "Your profile was updated.")
            except Exception:
                messages.error(request, "Your profile was not updated. Try again.")

    return render(request, "accounts/update_profile.html")


def user_profile_view(request: HttpRequest, user_name: str):

    try:
        user = User.objects.get(username=user_name)
        if not Profile.objects.filter(user=user).exists():
            Profile(user=user).save()
    except User.DoesNotExist:
        return render(request, "404.html", status=404)

    return render(request, "accounts/profile.html", {"user": user})
