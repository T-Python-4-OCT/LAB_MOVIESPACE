from django.db.models import Avg, Count
from django.http import HttpRequest
from django.shortcuts import render

from actors.models import Actor
from movies.models import Movie, Review


def home_view(request: HttpRequest):
    featured_movies = (
        Movie.objects.annotate(average_score=Avg("reviews__score"), gallery_count=Count("gallery", distinct=True))
        .filter(gallery_count__gt=0)
        .prefetch_related("gallery")
        .order_by("-release_year", "title")[:5]
    )

    recent_movies = Movie.objects.annotate(average_score=Avg("reviews__score")).order_by("-release_year", "title")[:8]

    top_rated_movies = (
        Movie.objects.annotate(average_score=Avg("reviews__score"), review_count=Count("reviews"))
        .filter(review_count__gt=0)
        .order_by("-average_score", "-review_count", "title")[:4]
    )

    top_actors = (
        Actor.objects.annotate(movie_count=Count("movies"))
        .order_by("-movie_count", "name")[:5]
    )

    latest_reviews = Review.objects.select_related("movie", "user").order_by("-created_at")[:6]

    context = {
        "featured_movies": featured_movies,
        "recent_movies": recent_movies,
        "top_rated_movies": top_rated_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
    }
    return render(request, "main/home.html", context)
