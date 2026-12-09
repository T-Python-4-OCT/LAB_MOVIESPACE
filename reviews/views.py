from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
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

