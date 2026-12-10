from django.db.models import Avg, Count
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from actors.models import Actor
from movies.models import Movie, Review


def home(request):
    movies = Movie.objects.prefetch_related("movie_categories").annotate(
        average_review_score=Avg("reviews__score")
    )[:4]
    actors = Actor.objects.annotate(
        movie_count=Count("movies", distinct=True)
    ).order_by("-movie_count", "name")[:6]
    latest_reviews = Review.objects.select_related("movie", "author")[:5]
    return render(
        request,
        "main/home.html",
        {"movies": movies, "actors": actors, "latest_reviews": latest_reviews},
    )


def toggle_theme(request):
    if request.method != "POST":
        return redirect("home")
    theme = "light" if request.COOKIES.get("theme", "dark") == "dark" else "dark"
    next_url = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = reverse("home")
    response = HttpResponseRedirect(next_url)
    response.set_cookie(
        "theme",
        theme,
        max_age=60 * 60 * 24 * 365,
        httponly=True,
        samesite="Lax",
        secure=request.is_secure(),
    )
    return response
