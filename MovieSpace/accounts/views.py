from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Avg, Count
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from movies import favorites
from movies.models import Movie

from .forms import LoginForm, ProfileForm, SignUpForm, UserUpdateForm
from .models import Profile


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
            with transaction.atomic():
                user = form.save()
                Profile.objects.create(user=user)
            favorites.move_session_to_account(request.session, user)
            login(request, user)
            messages.success(request, _("Welcome to MovieSpace, %(name)s! Your account is ready.") % {"name": user.username})
            return redirect(safe_next(request) or "accounts:profile_edit")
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
            favorites.move_session_to_account(request.session, user)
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


def profile_view(request: HttpRequest, username: str) -> HttpResponse:
    member = get_object_or_404(User, username=username)
    profile, _created = Profile.objects.get_or_create(user=member)
    reviews = member.reviews.select_related("movie")
    bookmarked = (
        Movie.objects.filter(bookmarks__user=member)
        .annotate(avg_score=Avg("reviews__score"), review_count=Count("reviews", distinct=True))
        .order_by("-bookmarks__created_at")
    )
    context = {
        "member": member,
        "profile": profile,
        "reviews": reviews,
        "bookmarked": bookmarked,
        "avg_given": reviews.aggregate(avg=Avg("score"))["avg"],
        "is_owner": request.user == member,
    }
    return render(request, "accounts/profile.html", context)


@login_required
def profile_edit_view(request: HttpRequest) -> HttpResponse:
    profile, _created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            old_avatar = profile.avatar.name
            with transaction.atomic():
                user_form.save()
                profile = profile_form.save()
                if old_avatar and old_avatar != profile.avatar.name:
                    storage = profile.avatar.storage
                    transaction.on_commit(lambda: storage.delete(old_avatar))
            messages.success(request, _("Your profile was updated."))
            return redirect("accounts:profile", username=request.user.username)
        messages.error(request, _("Please fix the errors below."))
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)

    return render(request, "accounts/profile_edit.html", {"user_form": user_form, "profile_form": profile_form, "profile": profile})
