from django.db.models import Avg, Count, F, Q
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.urls import reverse

from actors.models import Actor
from movies.models import Movie, Review


def home_view(request: HttpRequest) -> HttpResponse:
    movies = Movie.objects.annotate(avg_score=Avg("reviews__score"), review_count=Count("reviews"))

    top_movies = list(
        movies.filter(Q(imdb_rating__isnull=False) | Q(review_count__gt=0))
        .order_by(F("imdb_rating").desc(nulls_last=True), "-avg_score", "-review_count", "title")[:10]
    )
    recent_movies = list(movies.order_by("-release_year", "-id")[:10])
    top_actors = (
        Actor.objects.annotate(movie_count=Count("movies"))
        .filter(movie_count__gt=0)
        .order_by("-movie_count", "name")[:12]
    )
    latest_reviews = Review.objects.select_related("movie", "user__profile")[:6]

    featured = (top_movies or recent_movies)[:5]

    spotlight = next((m for m in recent_movies if m.trailer_url and (not featured or m != featured[0])), None)

    context = {
        "featured": featured,
        "spotlight": spotlight,
        "categories": category_tiles(),
        "top_movies": top_movies,
        "recent_movies": recent_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
    }
    return render(request, "main/home.html", context)


def category_tiles():
    counts = dict(Movie.objects.values_list("category").annotate(total=Count("id")).values_list("category", "total"))
    tiles = []
    for value, label in Movie.Category.choices:
        if not counts.get(value):
            continue
        movie = Movie.objects.filter(category=value).order_by("-release_year").first()
        picture = movie.backdrop or movie.featured_image or None
        tiles.append({
            "value": value,
            "label": label,
            "count": counts[value],
            "image": picture.url if picture else "",
        })
    return sorted(tiles, key=lambda tile: -tile["count"])


def search_view(request: HttpRequest) -> JsonResponse:
    query = request.GET.get("q", "").strip()
    if not query:
        return JsonResponse({"query": "", "movies": [], "actors": []})

    movies = Movie.objects.filter(title__icontains=query).order_by("-imdb_rating", "title")[:6]
    actors = (
        Actor.objects.filter(name__icontains=query)
        .annotate(movie_count=Count("movies"))
        .order_by("-movie_count", "name")[:4]
    )
    return JsonResponse({
        "query": query,
        "movies": [
            {
                "title": movie.title,
                "year": movie.release_year,
                "category": movie.get_category_display(),
                "imdb": str(movie.imdb_rating) if movie.imdb_rating else "",
                "image": movie.featured_image.url if movie.featured_image else "",
                "color": movie.theme_color,
                "url": reverse("movies:movie_detail", args=[movie.id]),
            }
            for movie in movies
        ],
        "actors": [
            {
                "name": actor.name,
                "movies": actor.movie_count,
                "image": actor.avatar.url if actor.avatar else "",
                "url": reverse("actors:actor_detail", args=[actor.id]),
            }
            for actor in actors
        ],
    })
