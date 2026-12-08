from django.db.models import Avg, Count, F
from django.http import HttpRequest
from django.shortcuts import render
from django.urls import reverse

from actors.models import Actor
from movies.models import Movie, Review


def home_view(request: HttpRequest):
    rated = Movie.objects.annotate(avg_score=Avg("reviews__score"), reviews_count=Count("reviews", distinct=True))

    # Trailer player at the top: the best-rated movies that have a trailer.
    # The first one is shown right away; JavaScript plays the rest one after another.
    with_trailer = rated.exclude(trailer_url="").order_by(F("avg_score").desc(nulls_last=True), "-reviews_count", "title")
    trailers = [movie for movie in with_trailer.prefetch_related("gallery")[0:10] if movie.youtube_id]
    featured = trailers[0] if trailers else None
    for movie in trailers:
        # a still from the movie shows behind the title until the trailer starts playing
        still = movie.gallery.all()[0] if movie.gallery.all() else None
        movie.backdrop = still.image.url if still else movie.featured_image.url
    trailer_data = [
        {
            "backdrop": movie.backdrop,
            "id": movie.id,
            "video": movie.youtube_id,
            "title": movie.title,
            "url": reverse("movies:movie_detail_view", args=[movie.id]),
            "poster": movie.featured_image.url,
            "year": movie.release_year,
            "age": movie.age_rating,
            "runtime": movie.runtime_display,
            "category": str(movie.get_category_display()),
            "score": round(movie.avg_score, 1) if movie.avg_score else None,
            "plot": movie.description,
            "director": movie.director,
        }
        for movie in trailers
    ]
    # Highest average review score first (movies without reviews go last)
    top_movies = rated.order_by(F("avg_score").desc(nulls_last=True), "-reviews_count", "-release_year")[0:6]
    recent_movies = rated.order_by("-release_year", "title")[0:6]
    # Actors ranked by how many movies they appear in
    top_actors = Actor.objects.annotate(movies_count=Count("movies", distinct=True)).order_by("-movies_count", "name")[0:6]
    latest_reviews = Review.objects.select_related("movie")[0:6]

    return render(request, "main/index.html", {
        "featured": featured,
        "trailers": trailers,
        "trailer_data": trailer_data,
        "top_movies": top_movies,
        "recent_movies": recent_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
        "stats": {"movies": Movie.objects.count(), "actors": Actor.objects.count(), "reviews": Review.objects.count()},
    })
