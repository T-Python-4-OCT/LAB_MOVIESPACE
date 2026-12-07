from django.db.models import Count, F
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from actors.models import Actor
from movies.forms import MovieFilterForm
from movies.models import Movie, Review
from movies.views import movies_with_scores


def home(request: HttpRequest) -> HttpResponse:
    # Top movies: the highest average review score first (movies with no reviews go last)
    top_movies = list(movies_with_scores().order_by(F("avg_score").desc(nulls_last=True), "-review_count", "title")[:4])

    # Browse by category: only the categories that have movies, with how many
    counts = dict(Movie.objects.values_list("category").annotate(total=Count("id")))
    categories = [(value, label, counts[value]) for value, label in Movie.Category.choices if value in counts]

    return render(request, "main/home.html", {
        "search_form": MovieFilterForm(),                    # the search box in the header (sends to All Movies)
        "poster_wall": Movie.objects.all()[:12],             # the posters behind the header
        "counts": {"movies": Movie.objects.count(), "actors": Actor.objects.count(), "reviews": Review.objects.count()},
        "categories": categories,
        "top_movies": top_movies,
        "recent_movies": movies_with_scores().order_by("-release_year", "title")[:4],
        # Top actors: the ones in the most movies on the site
        "top_actors": Actor.objects.annotate(movie_count=Count("movies")).filter(movie_count__gt=0)
                                   .order_by("-movie_count", "name")[:6],
        # Latest reviews: the newest first (Review.Meta.ordering = ["-created_at"])
        "latest_reviews": Review.objects.select_related("movie")[:6],
    })
