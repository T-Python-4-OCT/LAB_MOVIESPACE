from datetime import timedelta
from django.shortcuts import render
from django.http import HttpRequest
from django.db.models import Avg, Count, F
from django.utils import timezone
from movies.models import Movie, Review, FeaturedMovie
from actors.models import Actor


FEATURE_DAYS = 2


def get_featured_pick(best_movie):
    pick = FeaturedMovie.objects.first()
    now = timezone.now()

    if pick and now - pick.chosen_at < timedelta(days=FEATURE_DAYS):
        return pick

    if best_movie is None:
        return None

    if pick:
        pick.movie = best_movie
        pick.chosen_at = now
        pick.save()
        return pick

    return FeaturedMovie.objects.create(movie=best_movie, chosen_at=now)


def home(request: HttpRequest):
    ranked_movies = Movie.objects.annotate(
        avg_score=Avg("reviews__score"),
        review_count=Count("reviews"),
    ).order_by(F("avg_score").desc(nulls_last=True), "-release_year")

    pick = get_featured_pick(ranked_movies.first())

    featured_movie = None
    featured_until = None
    if pick:
        featured_movie = ranked_movies.filter(id=pick.movie_id).first()
        featured_until = pick.chosen_at + timedelta(days=FEATURE_DAYS)

    more_movies = ranked_movies.exclude(id=pick.movie_id)[:11] if pick else ranked_movies[:11]

    top_actors = Actor.objects.annotate(
        movie_count=Count("movies")
    ).order_by("-movie_count", "name")[:12]

    latest_reviews = Review.objects.select_related("movie" , "user").order_by("-created_at")[:4]

    return render(request, "main/home.html", {
        "featured_movie": featured_movie,
        "featured_until": featured_until,
        "more_movies": more_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
    })