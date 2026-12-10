from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from movies.models import Movie
from .forms import ReviewForm
from .models import Review


def review_list(request):
    reviews = Review.objects.select_related("movie", "user").all()
    return render(request, "reviews/review_list.html", {"reviews": reviews})


@login_required
def review_add(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method != "POST":
        return redirect("movies:detail", pk=movie.pk)

    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.movie = movie
        review.user = request.user
        review.save()
        messages.success(request, "Your review was submitted successfully.")
        return redirect("movies:detail", pk=movie.pk)

    return render(request, "movies/movie_detail.html", {"movie": movie, "review_form": form})


@permission_required("reviews.delete_review", raise_exception=True)
@require_POST
def review_delete(request, pk):
    review = get_object_or_404(Review.objects.select_related("movie"), pk=pk)
    movie_pk = review.movie.pk
    movie_title = review.movie.title
    review.delete()
    messages.success(request, f"The comment on {movie_title} was deleted.")

    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect("movies:detail", pk=movie_pk)

