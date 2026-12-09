from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from movies.models import Movie

from .forms import ReviewForm


@require_POST
def add_review(request, movie_id):
    """Save a signed-in user's review (POST only). If the form is invalid, show the movie page with the errors.

    Visitors who are not signed in cannot review: they are sent to the login page and brought back to the
    movie's reviews afterwards (the form data is not kept, so nothing is saved without an account).
    """
    movie = get_object_or_404(Movie, pk=movie_id)
    if not request.user.is_authenticated:
        messages.info(request, "Please sign in (or create a free account) to review this movie.")
        return redirect_to_login(f"{movie.get_absolute_url()}#reviews")
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.movie = movie
        review.user = request.user  # the review belongs to whoever is signed in — never taken from the form
        review.save()
        messages.success(request, "Thanks! Your review was added.")
        return redirect(f"{movie.get_absolute_url()}#reviews")

    messages.error(request, "Your review wasn't saved. Please fix the errors below.")
    from movies.views import movie_detail_context  # local import: keeps the apps loosely coupled
    context = movie_detail_context(movie, request.user)
    context["review_form"] = form
    return render(request, "movies/movie_detail.html", context, status=400)


def movie_rating(movie):
    """Average score and number of reviews of one movie, calculated with ORM aggregation."""
    return movie.reviews.aggregate(average=Avg("score"), count=Count("id"))
