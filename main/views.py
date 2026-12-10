
from django.db.models import Count, Avg
from django.shortcuts import render

from actors.models import Actor
from movies.models import Movie, Review


def home(request):
    featured_movies = Movie.objects.annotate(average_rating=Avg("reviews__score")).order_by(
        "-release_year", "-id"
    )[:4]

    top_actors = Actor.objects.annotate(
        movie_count=Count("movies")
    ).order_by("-movie_count", "name")[:4]

    latest_reviews = Review.objects.select_related(
        "movie"
    ).order_by("-created_at", "-id")[:4]
    poster_movies = Movie.objects.order_by("-release_year", "-id")[:8]
    context = {
        "featured_movies": featured_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
        "poster_movies": poster_movies,
    }

    return render(request, "main/home.html", context)


def page_not_found(request, exception):
    return render(
        request,
        "main/errors/404.html",
        status=404,
    )


def permission_denied(request, exception):
    return render(
        request,
        "main/errors/403.html",
        status=403,
    )
