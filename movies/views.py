from django.shortcuts import get_object_or_404, render
from .models import Movie
from reviews.forms import ReviewForm


def home(request):
    movies = Movie.objects.prefetch_related("cast", "credits")
    return render(request, "home.html", {"movies": movies})


def movie_list(request):
    movies = Movie.objects.prefetch_related("cast", "credits").all()
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    age_rating = request.GET.get("age_rating", "")

    if query:
        movies = movies.filter(title__icontains=query)
    if category in dict(Movie.CATEGORY_CHOICES):
        movies = movies.filter(category=category)
    if age_rating in dict(Movie.AGE_RATING_CHOICES):
        movies = movies.filter(age_rating=age_rating)

    return render(request, "movies/movie_list.html", {
        "movies": movies,
        "query": query,
        "selected_category": category,
        "selected_age_rating": age_rating,
        "categories": Movie.CATEGORY_CHOICES,
        "age_ratings": Movie.AGE_RATING_CHOICES,
    })


def movie_detail(request, pk):
    movie = get_object_or_404(
        Movie.objects.prefetch_related("cast", "credits", "gallery", "reviews"),
        pk=pk,
    )
    return render(request, "movies/movie_detail.html", {"movie": movie, "review_form": ReviewForm()})
