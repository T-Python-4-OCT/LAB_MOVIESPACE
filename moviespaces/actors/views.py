"""Views of the actors app: all actors (search), details, add, edit, delete."""

from django.contrib import messages
from django.db.models import Avg, Count
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from actors.forms import ActorForm, ActorSearchForm
from actors.models import Actor


def all_actors(request: HttpRequest) -> HttpResponse:
    """/actors/?q=tom -> part of the name, any capital letters."""
    form = ActorSearchForm(request.GET)
    # order_by again: Meta.ordering is not used in queries with annotate(Count(...))
    actors = Actor.objects.annotate(movie_count=Count("movies")).order_by("name")
    q = ""
    if form.is_valid():
        q = form.cleaned_data["q"].strip()
        if q:
            actors = actors.filter(name__icontains=q)
    return render(request, "actors/all_actors.html", {"form": form, "actors": actors, "q": q})


def actor_detail(request: HttpRequest, actor_id: int) -> HttpResponse:
    actor = get_object_or_404(Actor, id=actor_id)
    # The other side of the ManyToMany: the movies this actor appears in (related_name="movies")
    movies = actor.movies.annotate(avg_score=Avg("reviews__score"), review_count=Count("reviews", distinct=True)) \
                         .order_by("-release_year", "title")
    return render(request, "actors/actor_detail.html", {"actor": actor, "movies": movies})


def add_actor(request: HttpRequest) -> HttpResponse:
    form = ActorForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        messages.success(request, f"{actor.name} was added.")
        return redirect("actors:detail", actor_id=actor.id)
    return render(request, "actors/actor_form.html", {"form": form})


def edit_actor(request: HttpRequest, actor_id: int) -> HttpResponse:
    actor = get_object_or_404(Actor, id=actor_id)
    old_avatar = actor.avatar.name
    form = ActorForm(request.POST or None, request.FILES or None, instance=actor)
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        if "avatar" in form.changed_data and old_avatar:
            actor.avatar.storage.delete(old_avatar)        # the old avatar is replaced
        messages.success(request, f"{actor.name} was updated.")
        return redirect("actors:detail", actor_id=actor.id)
    return render(request, "actors/actor_form.html", {"form": form, "actor": actor})


def delete_actor(request: HttpRequest, actor_id: int) -> HttpResponse:
    """GET: the confirmation page.  POST: delete the actor (they are removed from the movies' cast)."""
    actor = get_object_or_404(Actor, id=actor_id)
    if request.method == "POST":
        name = actor.name
        actor.avatar.delete(save=False)
        actor.delete()
        messages.success(request, f"{name} was deleted.")
        return redirect("actors:all")
    return render(request, "actors/actor_delete.html", {"actor": actor, "movie_count": actor.movies.count()})
