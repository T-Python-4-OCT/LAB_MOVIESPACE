
from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import SignUpForm, UserLoginForm


def signup(request):
    if request.user.is_authenticated:
        return redirect("main:home")

    if request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account was created successfully.")
            return redirect("main:home")
    else:
        form = SignUpForm()

    return render(request, "users/signup.html", {"form": form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect("main:home")

    next_url = request.POST.get("next") or request.GET.get("next", "")
    safe_next = (
        next_url
        if url_has_allowed_host_and_scheme(
            url=next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        )
        else ""
    )

    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, "Logged in successfully.")
            return redirect(safe_next or "main:home")
    else:
        form = UserLoginForm(request)

    return render(
        request,
        "users/login.html",
        {"form": form, "next": safe_next},
    )


@require_POST
def user_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect("main:home")
