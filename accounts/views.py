from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import DatabaseError, transaction
from django.db.models import Avg, Count
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import SignUpForm, UserUpdateForm, ProfileForm
from .models import Profile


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
            try:
                with transaction.atomic():
                    user = form.save()
                    Profile.objects.create(user=user)
            except DatabaseError:
                messages.error(request, "Your account couldn't be created. Try again.")
            else:
                login(request, user)
                messages.success(request, f"Welcome to MovieSpace, {user.username}!")
                return redirect(next_url or "main:home")
        else:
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


def profile_page(request: HttpRequest, username: str):
    profile_user = User.objects.filter(username=username).first()
    if profile_user is None:
        messages.error(request, "That user doesn't exist.")
        return redirect("main:home")

    profile, created = Profile.objects.get_or_create(user=profile_user)

    reviews = profile_user.reviews.select_related("movie").order_by("-created_at")
    stats = reviews.aggregate(avg=Avg("score"), total=Count("id"))

    return render(request, "accounts/profile.html", {
        "profile_user": profile_user,
        "profile": profile,
        "reviews": reviews,
        "review_count": stats["total"],
        "avg_given": stats["avg"],
        "is_own_profile": request.user == profile_user,
    })


@login_required
def edit_profile(request: HttpRequest):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            with transaction.atomic():
                user_form.save()
                profile_form.save()
            messages.success(request, "Your profile was updated.")
            return redirect("accounts:profile", username=request.user.username)
        messages.error(request, "Your profile wasn't saved. Check the fields below.")
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)

    return render(request, "accounts/edit_profile.html", {
        "user_form": user_form,
        "profile_form": profile_form,
        "profile": profile,
    })