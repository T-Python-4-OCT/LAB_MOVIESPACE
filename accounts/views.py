"""Sign up, log in and log out.

* Sign up creates a regular user (not staff) and logs them in straight away.
* Both pages respect ?next= so a visitor who clicked "Sign in to review" comes back to the movie.
* Log out is POST only (Django 5 LogoutView), so a link cannot log someone out by accident.
"""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import LoginForm, SignUpForm


def safe_next(request, fallback="core:home"):
    """Only redirect to ?next= if it points to this site (prevents open redirects)."""
    nxt = request.POST.get("next") or request.GET.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return nxt
    return fallback


def signup(request):
    if request.user.is_authenticated:
        return redirect(safe_next(request))
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to H&HMDb, {user.username}! Your account was created.")
            return redirect(safe_next(request))
        messages.error(request, "Your account wasn't created. Please fix the errors below.")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form, "next": safe_next(request, "")})


class SignInView(auth_views.LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f"Welcome back, {form.get_user().username}!")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Wrong username or password.")
        return super().form_invalid(form)


class SignOutView(auth_views.LogoutView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        messages.info(request, "You have been signed out.")
        return response
