from django.shortcuts import render
from django.db.models import Count

from movies.models import Movie, Review
from actors.models import Actor


def home(request):

    recent_movies = Movie.objects.order_by("-release_year")[:4]

    top_actors = Actor.objects.annotate(
        movie_count=Count("movies")
    ).order_by("-movie_count")[:4]

    latest_reviews = Review.objects.order_by("-created_at")[:3]

    context = {
        "recent_movies": recent_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
    }

    return render(request, "main/home.html", context)