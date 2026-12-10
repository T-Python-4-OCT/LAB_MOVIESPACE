from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.db.models import Avg, Count
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.permissions import deny
from movies.models import Movie

from .forms import ReviewForm
from .models import Review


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


def delete_review(request, review_id):
    """Moderators (and the Admin) delete a review — POST with CSRF only. There is no view to edit reviews."""
    review = get_object_or_404(Review.objects.select_related("movie"), pk=review_id)
    movie = review.movie
    # Delete Permission on reviews: users without "reviews.delete_review" are refused (login page or 403)
    if not request.user.is_authenticated:
        return redirect_to_login(f"{movie.get_absolute_url()}#reviews")
    if not request.user.has_perm("reviews.delete_review"):
        return deny(request)
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])  # deleting is never done by just opening a link
    review.delete()
    messages.success(request, f"The review by {review.author_name} was deleted.")
    return redirect(f"{movie.get_absolute_url()}#reviews")


def movie_rating(movie):
    """Average score and number of reviews of one movie, calculated with ORM aggregation."""
    return movie.reviews.aggregate(average=Avg("score"), count=Count("id"))
