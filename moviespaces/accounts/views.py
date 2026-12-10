from django.contrib import messages
from django.db import transaction
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme

from accounts.forms import RegisterForm, ProfileEditForm
from accounts.models import Profile
from movies.models import Movie, Review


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


@login_required
def profile(request):
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    reviews = (Review.objects.filter(user=request.user)
               .select_related("movie").order_by("-created_at"))
    favorites = profile_obj.favorite_movies.all().order_by("title")
    bookmarks = profile_obj.bookmarked_movies.all().order_by("title")
    return render(request, "accounts/profile.html", {
        "profile_obj": profile_obj, "reviews": reviews, "favorites": favorites,
        "bookmarks": bookmarks
    })


@login_required
def edit_profile(request):
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileEditForm(
        request.POST or None, request.FILES or None, instance=profile_obj
    )
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile")
        messages.error(request, "Please correct the profile form errors.")
    return render(request, "accounts/profile_edit.html", {"form": form})


@login_required
@require_POST
def toggle_favorite(request, movie_id):
    movie = get_object_or_404(Movie, pk=movie_id)
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    with transaction.atomic():
        # Lock the owning profile row on DBs that support SELECT FOR UPDATE.
        profile_obj = Profile.objects.select_for_update().get(pk=profile_obj.pk)
        if profile_obj.favorite_movies.filter(pk=movie.pk).exists():
            profile_obj.favorite_movies.remove(movie)
            action = "Removed from"
        else:
            profile_obj.favorite_movies.add(movie)
            action = "Added to"
    messages.success(request, f"{action} favorites: {movie.title}.")
    # Only redirect to known safe internal route; never trust a client-provided next URL.
    return redirect("movies:detail", movie_id=movie.pk)


@login_required
@require_POST
def toggle_bookmark(request, movie_id):
    """Save/remove a movie for later without modifying Favorites.

    Uses an atomic transaction for read + M2M write, and locks the profile
    row on databases supporting select_for_update().
    """
    movie = get_object_or_404(Movie, pk=movie_id)
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    with transaction.atomic():
        profile_obj = Profile.objects.select_for_update().get(pk=profile_obj.pk)
        if profile_obj.bookmarked_movies.filter(pk=movie.pk).exists():
            profile_obj.bookmarked_movies.remove(movie)
            action = "Removed from Watch Later"
        else:
            profile_obj.bookmarked_movies.add(movie)
            action = "Added to Watch Later"
    messages.success(request, f"{action}: {movie.title}.")
    return redirect("movies:detail", movie_id=movie.pk)
