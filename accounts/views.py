from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db import transaction
from django.shortcuts import redirect, render

from .models import Profile


def sign_up(request):
    errors = []
    values = {}

    if request.method == "POST":
        values = {
            "username": request.POST.get("username", "").strip(),
            "first_name": request.POST.get("first_name", "").strip(),
            "last_name": request.POST.get("last_name", "").strip(),
            "about": request.POST.get("about", "").strip(),
            "twitch_link": request.POST.get("twitch_link", "").strip(),
        }
        password = request.POST.get("password", "")
        password_confirmation = request.POST.get("password_confirmation", "")

        if not values["username"]:
            errors.append("Username is required.")
        else:
            try:
                User._meta.get_field("username").run_validators(values["username"])
            except ValidationError as exc:
                errors.extend(exc.messages)
            if User.objects.filter(username=values["username"]).exists():
                errors.append("That username is already taken.")

        if password != password_confirmation:
            errors.append("The passwords do not match.")

        pending_user = User(
            username=values["username"],
            first_name=values["first_name"],
            last_name=values["last_name"],
        )
        try:
            validate_password(password, user=pending_user)
        except ValidationError as exc:
            errors.extend(exc.messages)

        if not errors:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=values["username"],
                    password=password,
                    first_name=values["first_name"],
                    last_name=values["last_name"],
                )
                profile = Profile(user=user, about=values["about"], twitch_link=values["twitch_link"])
                if request.FILES.get("avatar"):
                    profile.avatar = request.FILES["avatar"]
                profile.save()
            login(request, user)
            return redirect("home")

    return render(
        request,
        "accounts/signup.html",
        {"errors": errors, "values": values},
    )


def sign_in(request):
    error = ""

    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password"),
        )
        if user is not None:
            login(request, user)
            return redirect("home")

        error = "Username or password is incorrect."

    return render(request, "accounts/signin.html", {"error": error})


def log_out(request):
    if request.method == "POST":
        logout(request)

    return redirect("home")


@login_required(login_url="accounts:signin")
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    errors = []
    profile_username = request.user.username

    if request.method == "POST":
        profile_username = request.POST.get("username", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        about = request.POST.get("about", "").strip()
        twitch_link = request.POST.get("twitch_link", "").strip()

        if not profile_username:
            errors.append("Username is required.")
        else:
            try:
                User._meta.get_field("username").run_validators(profile_username)
            except ValidationError as exc:
                errors.extend(exc.messages)
            if User.objects.filter(username=profile_username).exclude(pk=request.user.pk).exists():
                errors.append("That username is already taken.")

        if twitch_link:
            try:
                URLValidator()(twitch_link)
            except ValidationError:
                errors.append("Enter a valid Twitch link.")

        if not errors:
            request.user.username = profile_username
            request.user.first_name = first_name
            request.user.last_name = last_name
            request.user.save(update_fields=["username", "first_name", "last_name"])

            profile.about = about
            profile.twitch_link = twitch_link
            if request.FILES.get("avatar"):
                profile.avatar = request.FILES["avatar"]
            profile.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")

        profile.about = about
        profile.twitch_link = twitch_link
        request.user.username = profile_username
        request.user.first_name = first_name
        request.user.last_name = last_name

    return render(
        request,
        "accounts/profile.html",
        {
            "profile": profile,
            "errors": errors,
            "profile_username": profile_username,
            "user_reviews": request.user.reviews.select_related("movie").order_by("-created_at"),
        },
    )
