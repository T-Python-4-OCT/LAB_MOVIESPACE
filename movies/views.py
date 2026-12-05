from django.shortcuts import get_object_or_404, render
from reviews.forms import ReviewForm
from .models import Movie


def home(request):
    movies = Movie.objects.prefetch_related("cast", "credits")
    return render(request, "home.html", {"movies": movies})


def movie_detail(request, pk):
    movie = get_object_or_404(
        Movie.objects.prefetch_related("cast", "credits", "gallery", "reviews"),
        pk=pk,
    )
    return render(request, "movies/movie_detail.html", {"movie": movie, "review_form": ReviewForm()})