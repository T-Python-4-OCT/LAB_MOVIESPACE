from urllib.parse import urlsplit

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST, require_http_methods

from movies.localization import text
from .forms import LoginForm, ProfileDetailsForm, ProfileForm, RegistrationForm
from .models import Profile


def next_page(request):
    destination = request.POST.get("next", request.GET.get("next", ""))
    auth_pages = {reverse(name) for name in ("login", "register", "logout")}
    if (url_has_allowed_host_and_scheme(destination, {request.get_host()}, require_https=request.is_secure())
            and urlsplit(destination).path not in auth_pages):
        return destination
    return reverse("home")


@sensitive_post_parameters("password1", "password2")
@never_cache
@require_http_methods(["GET", "POST"])
def register(request):
    destination = next_page(request)
    if request.user.is_authenticated:
        return redirect(destination)
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        # User creation and its OneToOne profile succeed or roll back together.
        with transaction.atomic():
            user = form.save()
        login(request, user)
        messages.success(request, text("Your account is ready. Welcome to MovieSpace."))
        return redirect(destination)
    return render(request, "accounts/auth.html", {"form": form, "registering": True, "next": destination})


@sensitive_post_parameters("password")
@never_cache
@require_http_methods(["GET", "POST"])
def sign_in(request):
    destination = next_page(request)
    if request.user.is_authenticated:
        return redirect(destination)
    form = LoginForm(request, data=request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        messages.success(request, text("Welcome back. You are now signed in."))
        return redirect(destination)
    return render(request, "accounts/auth.html", {"form": form, "registering": False, "next": destination})


@require_POST
def sign_out(request):
    logout(request)
    messages.success(request, text("You have signed out."))
    return redirect("home")


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def profile(request):
    # Bind only the signed-in user; never accept an account ID from the browser.
    form = ProfileForm(request.POST if request.method == "POST" else None, instance=request.user)
    details = getattr(request.user, "profile", None) or Profile(user=request.user)
    details_form = ProfileDetailsForm(request.POST if request.method == "POST" else None,
                                      request.FILES or None, instance=details)
    if request.method == "POST":
        valid_user = form.is_valid()
        valid_details = details_form.is_valid()
    else:
        valid_user = valid_details = False
    if valid_user and valid_details:
        with transaction.atomic():
            form.save()
            details_form.save()
        messages.success(request, text("Your profile has been updated."))
        return redirect("profile")
    return render(request, "accounts/profile.html", {
        "form": form, "details_form": details_form, "profile": details,
        "saved_count": request.user.bookmarks.count(),
        "review_count": request.user.movie_reviews.count(),
        "recent_bookmarks": request.user.bookmarks.select_related("movie").order_by("-created_at")[:3],
    })
