from django.db.models import Avg, Count
from django.http import HttpRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from .forms import ActorForm
from .models import Actor


def all_actors_view(request: HttpRequest):
    search = request.GET.get("search", "").strip()
    actors = Actor.objects.annotate(movies_count=Count("movies"))
    if search:
        actors = actors.filter(name__icontains=search)

    return render(request, "actors/all_actors.html", {"actors": actors, "search": search})


def actor_detail_view(request: HttpRequest, actor_id: int):
    actor = get_object_or_404(Actor, pk=actor_id)
    # Reverse side of Movie.cast (related_name="movies"), newest first
    movies = actor.movies.annotate(avg_score=Avg("reviews__score")).order_by("-release_year")
    # Actors who share the most movies with this actor
    co_stars = (
        Actor.objects.filter(movies__cast=actor).exclude(pk=actor.pk)
        .annotate(shared=Count("movies")).order_by("-shared", "name")[0:6]
    )
    return render(request, "actors/actor_detail.html", {
        "actor": actor,
        "movies": movies,
        "co_stars": co_stars,
        "avg_score": movies.aggregate(avg=Avg("reviews__score"))["avg"],
    })


def add_actor_view(request: HttpRequest):
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            return redirect("actors:actor_detail_view", actor_id=actor.id)
    else:
        form = ActorForm()

    return render(request, "actors/actor_form.html", {"form": form, "title": _("Add Actor")})


def update_actor_view(request: HttpRequest, actor_id: int):
    actor = get_object_or_404(Actor, pk=actor_id)

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            return redirect("actors:actor_detail_view", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    return render(request, "actors/actor_form.html", {"form": form, "actor": actor, "title": _("Edit Actor")})


def delete_actor_view(request: HttpRequest, actor_id: int):
    actor = get_object_or_404(Actor, pk=actor_id)

    if request.method == "POST":
        actor.delete()
        return redirect("actors:all_actors_view")

    return render(request, "main/confirm_delete.html", {
        "item_name": actor.name,
        "item_type": "actor",
        "cancel_url": reverse("actors:actor_detail_view", args=[actor.id]),
    })
