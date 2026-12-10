from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from movies.models import Movie, Review
from .forms import AvatarForm
from .models import Bookmark, Profile


@login_required(login_url="users:login")
def profile_view(request):
    with transaction.atomic():
        profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = AvatarForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, "Profile picture updated successfully.")
            return redirect("profiles:profile")
    else:
        form = AvatarForm(instance=profile)

    return render(request, "profiles/profile.html", {
        "profile": profile,
        "form": form,
        "bookmarks_count": Bookmark.objects.filter(user=request.user).count(),
        "my_reviews": Review.objects.filter(user=request.user).select_related("movie").order_by("-created_at", "-id"),
    })


@login_required(login_url="users:login")
def bookmark_list(request):
    bookmarks = Bookmark.objects.filter(user=request.user).select_related("movie")
    movies = [bookmark.movie for bookmark in bookmarks]
    bookmarked_ids = {movie.id for movie in movies}
    return render(request, "profiles/bookmarks.html", {
        "movies": movies,
        "bookmarked_ids": bookmarked_ids,
        "bookmarks_count": len(bookmarked_ids),
    })


@login_required(login_url="users:login")
@require_POST
def bookmark_toggle(request, movie_id):
    movie = get_object_or_404(Movie, pk=movie_id)

    with transaction.atomic():
        bookmark, created = Bookmark.objects.get_or_create(
            user=request.user,
            movie=movie,
        )
        if not created:
            bookmark.delete()

    if created:
        messages.success(request, "Movie added to your bookmarks.")
    else:
        messages.success(request, "Movie removed from your bookmarks.")

    return redirect("movies:detail", movie_id=movie.id)
