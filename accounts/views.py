from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User, Group
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db import DatabaseError, transaction
from django.db.models import Avg, Count, Q
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import SignUpForm, UserUpdateForm, ProfileForm
from .models import Profile

ROLE_GROUPS = {
    "Editors": "Editor",
    "Moderators": "Moderator",
}

USERS_PER_PAGE = 12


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

    reviews = profile_user.reviews.select_related("movie", "user__profile").order_by("-created_at")
    stats = reviews.aggregate(avg=Avg("score"), total=Count("id"))

    return render(request, "accounts/profile.html", {
        "profile_user": profile_user,
        "profile": profile,
        "reviews": reviews,
        "review_count": stats["total"],
        "avg_given": stats["avg"],
        "is_own_profile": request.user == profile_user,
        "group_names": set(profile_user.groups.values_list("name", flat=True)),
        "roles": ROLE_GROUPS.items(),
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


def toggle_role(request: HttpRequest, username: str, group_name: str):
    if request.method != "POST" or not request.user.is_superuser or group_name not in ROLE_GROUPS:
        return redirect("accounts:profile", username=username)

    target = User.objects.filter(username=username).first()
    if target is None:
        messages.error(request, "That user doesn't exist.")
        return redirect("main:home")

    group, created = Group.objects.get_or_create(name=group_name)
    label = ROLE_GROUPS[group_name]

    if target.groups.filter(name=group_name).exists():
        target.groups.remove(group)
        messages.success(request, f"{target.username} is no longer a {label}.")
    else:
        target.groups.add(group)
        messages.success(request, f"{target.username} is now a {label}.")

    return redirect("accounts:profile", username=target.username)


def all_users(request: HttpRequest):
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())

    if not request.user.is_superuser:
        messages.error(request, "Only admins can see the list of users.")
        return redirect("main:home")

    q = request.GET.get("q", "").strip()
    role = request.GET.get("role", "")

    users = (
        User.objects
        .select_related("profile")
        .prefetch_related("groups")
        .annotate(review_count=Count("reviews"))
        .order_by("-is_superuser", "username")
    )

    if q:
        users = users.filter(
            Q(username__icontains=q) | Q(email__icontains=q) |
            Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )

    if role == "admins":
        users = users.filter(is_superuser=True)
    elif role in ROLE_GROUPS:
        users = users.filter(groups__name=role)
    elif role == "members":
        users = users.filter(is_superuser=False, groups__isnull=True)
    else:
        role = ""

    paginator = Paginator(users, USERS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "accounts/all_users.html", {
        "page_obj": page_obj,
        "query_string": params.urlencode(),
        "q": q,
        "role": role,
        "role_choices": [
            ("admins", "Admins"),
            ("Editors", "Editors"),
            ("Moderators", "Moderators"),
            ("members", "Members (no role)"),
        ],
        "is_filtered": bool(q or role),
    })