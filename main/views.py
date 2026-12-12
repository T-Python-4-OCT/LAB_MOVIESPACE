from django.shortcuts import render
from django.http import HttpRequest
from django.db.models import Avg, Count, F
from movies.models import Movie, Review
from actors.models import Actor


def home_view(request: HttpRequest):
    top_movies = (
        Movie.objects.annotate(avg_score=Avg("reviews__score"))
        .order_by(F("avg_score").desc(nulls_last=True), "-release_year")[:4]
    )

    top_actors = (
        Actor.objects.annotate(movie_count=Count("movies"))
        .order_by("-movie_count", "name")[:6]
    )

    latest_reviews = Review.objects.select_related("movie", "user__profile").order_by("-created_at")[:5]

    return render(request, "main/index.html", {
        "top_movies": top_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
    })