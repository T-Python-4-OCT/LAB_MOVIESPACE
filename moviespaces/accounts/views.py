from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme

from accounts.forms import RegisterForm


class MovieLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, "You are now signed in.")
        return super().form_valid(form)


class MovieLogoutView(LogoutView):
    next_page = reverse_lazy("main:home")

    def post(self, request, *args, **kwargs):
        messages.success(request, "You have signed out.")
        return super().post(request, *args, **kwargs)


def register(request):
    if request.user.is_authenticated:
        return redirect("main:home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()  # ordinary users: is_staff=False, is_superuser=False
        login(request, user)
        messages.success(request, "Account created. Welcome to MovieSpaces!")
        next_url = request.POST.get("next") or request.GET.get("next")
        if next_url and url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
            return redirect(next_url)
        return redirect("main:home")
    return render(request, "accounts/register.html", {"form": form})
