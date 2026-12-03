from django.db.models import Count
from django.shortcuts import render

from actors.models import Actor
from movies.models import Movie
from reviews.models import Review


# Prepare the homepage sections from the database.
def home(request):
    recent_movies = Movie.objects.order_by("-release_year", "title")[:6]

    top_actors = Actor.objects.annotate(
        movie_count=Count("movies")
    ).order_by("-movie_count", "name")[:5]

    latest_reviews = Review.objects.select_related(
        "movie"
    ).order_by("-created_at")[:5]

    return render(request, "core/home.html", {
        "recent_movies": recent_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
    })