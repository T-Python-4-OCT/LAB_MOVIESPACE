"""Core app — home page, site-wide search, search suggestions and the watchlist page (function-based views)."""
from django.db.models import Avg, Count, F, Prefetch, Q
from django.http import JsonResponse
from django.shortcuts import render

from actors.models import Actor, Director
from movies.models import Movie
from reviews.models import Review

HERO_SLIDES = 5
TOP_MOVIES = 12
TOP_ACTORS = 12
TOP_DIRECTORS = 8
LATEST_REVIEWS = 6
SUGGEST_MOVIES = 6
SUGGEST_PEOPLE = 4


def rated_movies():
    """Every movie with its average visitor score and number of reviews (ORM aggregation)."""
    return Movie.objects.annotate(avg_score=Avg("reviews__score"), review_count=Count("reviews", distinct=True))


def home(request):
    rated = rated_movies()
    # Top rated: highest average first; movies without reviews go last, then the newest
    top_movies = rated.order_by(F("avg_score").desc(nulls_last=True), "-release_year", "title")
    featured = list(top_movies.select_related("director").prefetch_related("images")[:HERO_SLIDES])
    for movie in featured:  # a wide gallery still makes the best hero backdrop
        first = movie.images.all()[:1]
        movie.backdrop = first[0].image if first else movie.featured_image

    genre_counts = dict(Movie.objects.values_list("category").annotate(n=Count("id")))
    genre_images = {}  # the best rated poster of each genre
    for movie in top_movies:
        genre_images.setdefault(movie.category, movie.featured_image.url)
    genres = [(value, label, genre_counts.get(value, 0), genre_images.get(value))
              for value, label in Movie.Category.choices]

    return render(request, "core/home.html", {
        "featured": featured,
        "top_movies": top_movies[:TOP_MOVIES],
        "recent_movies": rated.order_by("-release_year", "-created_at")[:TOP_MOVIES],
        "classics": rated.filter(release_year__lt=2000).order_by("release_year")[:TOP_MOVIES],
        "genres": genres,
        "top_actors": Actor.objects.annotate(movie_count=Count("movies")).filter(movie_count__gt=0)
                                   .order_by("-movie_count", "name")[:TOP_ACTORS],
        "top_directors": Director.objects.annotate(movie_count=Count("movies")).filter(movie_count__gt=0)
                                         .order_by("-movie_count", "name")[:TOP_DIRECTORS],
        "latest_reviews": Review.objects.select_related("movie", "user").order_by("-created_at")[:LATEST_REVIEWS],
    })


def search(request):
    """Site-wide search (header search box): titles and people in one results page.

    ?q=<text>&type=all|titles|people
    """
    q = request.GET.get("q", "").strip()
    kind = request.GET.get("type", "all")
    if kind not in ("all", "titles", "people"):
        kind = "all"
    movies = actors = directors = []
    if q:
        if kind in ("all", "titles"):
            movies = rated_movies().select_related("director").prefetch_related(
                Prefetch("cast", queryset=Actor.objects.order_by("pk"))).filter(
                Q(title__icontains=q) | Q(cast__name__icontains=q) | Q(director__name__icontains=q)
            ).distinct().order_by("-release_year", "title")
        if kind in ("all", "people"):
            actors = Actor.objects.annotate(movie_count=Count("movies")).filter(name__icontains=q).order_by("name")
            directors = Director.objects.annotate(movie_count=Count("movies")).filter(name__icontains=q).order_by("name")
    return render(request, "core/search.html", {
        "q": q, "type": kind, "movies": movies, "actors": actors, "directors": directors,
        "people_count": len(actors) + len(directors),
        "total": len(movies) + len(actors) + len(directors),
    })


def search_suggest(request):
    """JSON for the header's live suggestions: ?q=<text> -> {"movies": [...], "people": [...]}."""
    q = request.GET.get("q", "").strip()
    if not q:
        return JsonResponse({"movies": [], "people": []})

    movies = []
    for movie in (Movie.objects.filter(title__icontains=q)
                  .prefetch_related(Prefetch("cast", queryset=Actor.objects.order_by("pk")))
                  .order_by("-release_year", "title")[:SUGGEST_MOVIES]):
        movies.append({
            "title": movie.title,
            "year": movie.release_year,
            "url": movie.get_absolute_url(),
            "image": movie.featured_image.url if movie.featured_image else "",
            "extra": ", ".join(a.name for a in list(movie.cast.all())[:2]),
        })

    people = []
    for model, role in ((Actor, "Actor"), (Director, "Director")):
        for person in model.objects.filter(name__icontains=q).prefetch_related("movies")[:SUGGEST_PEOPLE]:
            known = person.movies.order_by("-release_year").first()
            people.append({
                "name": person.name,
                "url": person.get_absolute_url(),
                "image": person.avatar.url if person.avatar else "",
                "extra": f"{role}, {known.title} ({known.release_year})" if known else role,
            })
    return JsonResponse({"movies": movies, "people": people[:SUGGEST_PEOPLE + 2]})


def watchlist(request):
    """The visitor's watchlist. It is kept in the browser (localStorage) — no account needed."""
    return render(request, "core/watchlist.html")


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
