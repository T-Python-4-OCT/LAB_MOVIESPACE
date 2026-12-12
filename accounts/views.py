from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils.http import url_has_allowed_host_and_scheme
from datetime import date
from PIL import Image
from .models import Profile
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.core.files.storage import default_storage



def parse_birth_date(value: str):
    """Returns (date, error)."""
    if not value:
        return None, "Birth date is required."
    try:
        birth_date = date.fromisoformat(value)
    except ValueError:
        return None, "Please enter a valid date."
    if birth_date > date.today():
        return None, "Birth date can't be in the future."
    if birth_date.year < 1900:
        return None, "Please enter a valid birth date."
    return birth_date, None


def is_valid_image(file) -> bool:
    try:
        Image.open(file).verify()
        file.seek(0)
        return True
    except Exception:
        return False

def get_safe_next(request: HttpRequest):
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return None


def signup_view(request: HttpRequest):
    if request.user.is_authenticated:
        return redirect("main:home_view")

    errors = {}
    data = {}

    if request.method == "POST":
        data = {
            "username": request.POST.get("username", "").strip(),
            "email": request.POST.get("email", "").strip(),
            "first_name": request.POST.get("first_name", "").strip(),
            "last_name": request.POST.get("last_name", "").strip(),
            "birth_date": request.POST.get("birth_date", "").strip(),
        }
        password = request.POST.get("password", "")
        password_confirm = request.POST.get("password_confirm", "")
        avatar = request.FILES.get("avatar")

        # Username
        if not data["username"]:
            errors["username"] = "Username is required."
        elif User.objects.filter(username__iexact=data["username"]).exists():
            errors["username"] = "This username is already taken."

        # Password
        if password != password_confirm:
            errors["password_confirm"] = "Passwords do not match."
        else:
            try:
                validate_password(password)
            except ValidationError as e:
                errors["password"] = e.messages[0]

        # Birth date
        birth_date = None
        if not data["birth_date"]:
            errors["birth_date"] = "Birth date is required."
        else:
            try:
                birth_date = date.fromisoformat(data["birth_date"])
                if birth_date > date.today():
                    errors["birth_date"] = "Birth date can't be in the future."
                elif birth_date.year < 1900:
                    errors["birth_date"] = "Please enter a valid birth date."
            except ValueError:
                errors["birth_date"] = "Please enter a valid date."

        # Avatar (optional)
        if avatar:
            try:
                Image.open(avatar).verify()
                avatar.seek(0)
            except Exception:
                errors["avatar"] = "Please upload a valid image file."

        if not errors:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=data["username"],
                    email=data["email"],
                    password=password,
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                )
                Profile.objects.create(user=user, birth_date=birth_date, avatar=avatar)

            login(request, user)
            messages.success(request, f"Welcome to MovieSpace, {user.username}!")
            return redirect(get_safe_next(request) or "main:home_view")

    return render(request, "accounts/signup.html", {
        "errors": errors,
        "data": data,
        "next": request.POST.get("next") or request.GET.get("next", ""),
        "today": date.today().isoformat(),
    })


def login_view(request: HttpRequest):
    if request.user.is_authenticated:
        return redirect("main:home_view")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(get_safe_next(request) or "main:home_view")

        messages.error(request, "Invalid username or password.")

    return render(request, "accounts/login.html", {
        "next": request.POST.get("next") or request.GET.get("next", ""),
        "username": request.POST.get("username", ""),
    })


def logout_view(request: HttpRequest):
    if request.method == "POST":
        logout(request)
        messages.success(request, "You have been logged out.")
    return redirect("main:home_view")


def profile_view(request: HttpRequest, username: str):
    profile_user = get_object_or_404(User, username=username)
    profile, _ = Profile.objects.get_or_create(user=profile_user)
    reviews = profile_user.reviews.select_related("movie").order_by("-created_at")

    return render(request, "accounts/profile.html", {
        "profile_user": profile_user,
        "profile": profile,
        "reviews": reviews,
        "is_owner": request.user == profile_user,
    })

@login_required
def edit_profile_view(request: HttpRequest):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)
    errors = {}

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        birth_date, error = parse_birth_date(request.POST.get("birth_date", "").strip())
        avatar = request.FILES.get("avatar")
        remove_avatar = request.POST.get("remove_avatar") == "on"

        if error:
            errors["birth_date"] = error
        if avatar and not is_valid_image(avatar):
            errors["avatar"] = "Please upload a valid image file."

        if not errors:
            old_avatar_name = profile.avatar.name

            user.first_name = first_name
            user.last_name = last_name
            user.email = email

            profile.birth_date = birth_date
            if avatar:
                profile.avatar = avatar
            elif remove_avatar:
                profile.avatar = ""

            with transaction.atomic():
                user.save()
                profile.save()

                if old_avatar_name and (avatar or remove_avatar):
                    transaction.on_commit(lambda: default_storage.delete(old_avatar_name))

            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile_view", username=user.username)

    return render(request, "accounts/edit_profile.html", {
        "profile": profile,
        "errors": errors,
        "today": date.today().isoformat(),
    })