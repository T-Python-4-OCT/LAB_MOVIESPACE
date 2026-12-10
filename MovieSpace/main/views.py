from django.shortcuts import render
from django.http import HttpRequest
from django.db.models import Avg, Count
from movies.models import Movie, Review
from actors.models import Actor


def home_view(request: HttpRequest):
    top_rated_movies = Movie.objects.annotate(avg_score=Avg("reviews__score"), reviews_count=Count("reviews")).filter(reviews_count__gt=0).order_by("-avg_score", "-reviews_count", "-release_year")[:4]
    top_rated_ids = [movie.id for movie in top_rated_movies]
    latest_movies = Movie.objects.exclude(id__in=top_rated_ids).annotate(avg_score=Avg("reviews__score")).order_by("-release_year")[:4]
    top_actors = Actor.objects.annotate(movies_count=Count("movies")).order_by("-movies_count", "name")[:6]
    latest_reviews = Review.objects.order_by("-created_at")[:5]

    return render(request, "main/home.html", {"top_rated_movies": top_rated_movies, "latest_movies": latest_movies, "top_actors": top_actors, "latest_reviews": latest_reviews})