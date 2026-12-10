from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from movies.models import Movie

from .forms import ProfileForm
from .models import Bookmark, Profile


def register(request):
    if request.user.is_authenticated:
        return redirect("movies:home")

    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
            Profile.objects.get_or_create(user=user)
        login(request, user)
        messages.success(request, "Your account was created successfully.")
        return redirect("accounts:profile")

    return render(request, "registration/register.html", {"form": form})


@login_required
def profile(request):
    user_profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=user_profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile was updated.")
        return redirect("accounts:profile")

    bookmarks = user_profile.bookmarks.select_related("movie").all()
    reviews = request.user.movie_reviews.select_related("movie").all()
    return render(request, "accounts/profile.html", {
        "form": form,
        "profile_user": request.user,
        "bookmarks": bookmarks,
        "reviews": reviews,
    })


@login_required
@require_POST
def bookmark_toggle(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    user_profile, _ = Profile.objects.get_or_create(user=request.user)

    with transaction.atomic():
        bookmark, created = Bookmark.objects.get_or_create(profile=user_profile, movie=movie)
        if created:
            messages.success(request, f"{movie.title} was added to your bookmarks.")
        else:
            bookmark.delete()
            messages.success(request, f"{movie.title} was removed from your bookmarks.")

    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect("movies:detail", pk=movie.pk)
