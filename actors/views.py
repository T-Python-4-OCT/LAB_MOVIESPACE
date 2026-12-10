"""Actors app — function-based views only."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, F, Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from core.permissions import deny
from movies.models import Movie

from .forms import ActorForm
from .models import Actor, Director


ACTORS_PER_PAGE = 6


def actor_list(request):
    """All Actors, with a partial, case-insensitive name search (GET ?q=) and pagination (?page=), 6 per page."""
    q = request.GET.get("q", "").strip()
    newest_first = Prefetch("movies", queryset=Movie.objects.order_by("-release_year"))
    actors = Actor.objects.annotate(movie_count=Count("movies")).prefetch_related(newest_first)
    if q:
        actors = actors.filter(name__icontains=q)
    directors = Director.objects.annotate(movie_count=Count("movies")).prefetch_related(newest_first)
    if q:
        directors = directors.filter(name__icontains=q)
    page_obj = Paginator(actors.order_by("name"), ACTORS_PER_PAGE).get_page(request.GET.get("page"))
    return render(request, "actors/actor_list.html", {
        "actors": page_obj, "page_obj": page_obj, "directors": directors.order_by("name"),
        "q": q, "total": Actor.objects.count(),
    })


def _person_movies(person):
    return (person.movies.annotate(avg_score=Avg("reviews__score"), review_count=Count("reviews", distinct=True))
            .select_related("director").prefetch_related(Prefetch("cast", queryset=Actor.objects.order_by("pk")))
            .order_by("-release_year", "title"))


def _person_page(request, person, role):
    movies = _person_movies(person)
    known_for = movies.order_by(F("avg_score").desc(nulls_last=True), "-release_year")[:4]
    return render(request, "actors/actor_detail.html", {
        "person": person, "movies": movies, "known_for": known_for, "role": role,
    })


def actor_detail(request, actor_id):
    return _person_page(request, get_object_or_404(Actor, pk=actor_id), "Actor")


def director_detail(request, director_id):
    return _person_page(request, get_object_or_404(Director, pk=director_id), "Director")


def actor_create(request):
    if not request.user.has_perm("actors.add_actor"):
        return deny(request)
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            messages.success(request, f"{actor.name} was added.")
            return redirect(actor)
        messages.error(request, "The actor wasn't saved. Please fix the errors below.")
    else:
        form = ActorForm()
    return render(request, "actors/actor_form.html", {"form": form, "is_edit": False})


def actor_edit(request, actor_id):
    if not request.user.has_perm("actors.change_actor"):
        return deny(request)
    actor = get_object_or_404(Actor, pk=actor_id)
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            messages.success(request, f"{actor.name} was updated.")
            return redirect(actor)
        messages.error(request, "The changes weren't saved. Please fix the errors below.")
    else:
        form = ActorForm(instance=actor)
    return render(request, "actors/actor_form.html", {"form": form, "actor": actor, "is_edit": True})


def actor_delete(request, actor_id):
    """GET shows the confirmation page; only POST deletes."""
    if not request.user.has_perm("actors.delete_actor"):
        return deny(request)
    actor = get_object_or_404(Actor.objects.annotate(movie_count=Count("movies")), pk=actor_id)
    if request.method == "POST":
        name = actor.name
        actor.delete()  # removes the actor from every movie's cast, the movies stay
        messages.success(request, f"{name} was deleted.")
        return redirect("actors:actor_list")
    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})
