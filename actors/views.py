from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpRequest
from django.contrib import messages
from .models import Actor
from .forms import ActorForm
from django.core.paginator import Paginator
from django.db.models import Count
from movies.decorators import perm_required


def all_actors_view(request: HttpRequest):
    query = request.GET.get("q", "").strip()

    actors = Actor.objects.annotate(movie_count=Count("movies")).order_by("name")
    if query:
        actors = actors.filter(name__icontains=query)

    paginator = Paginator(actors, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "actors/all_actors.html", {
        "page_obj": page_obj,
        "total": paginator.count,
        "query": query,
    })


@perm_required("actors.add_actor")
def add_actor_view(request: HttpRequest):
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            messages.success(request, f"{actor.name} was added successfully.")
            return redirect("actors:actor_detail_view", actor_id=actor.id)
    else:
        form = ActorForm()

    return render(request, "actors/actor_form.html", {
        "form": form,
        "page_title": "Add Actor",
    })


def actor_detail_view(request: HttpRequest, actor_id: int):
    actor = get_object_or_404(Actor, pk=actor_id)
    movies = actor.movies.order_by("-release_year")
    return render(request, "actors/actor_detail.html", {"actor": actor, "movies": movies})


@perm_required("actors.change_actor")
def update_actor_view(request: HttpRequest, actor_id: int):
    actor = get_object_or_404(Actor, pk=actor_id)

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            messages.success(request, f"{actor.name} was updated successfully.")
            return redirect("actors:actor_detail_view", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    return render(request, "actors/actor_form.html", {
        "form": form,
        "actor": actor,
        "page_title": f"Edit {actor.name}",
    })


@perm_required("actors.delete_actor")
def delete_actor_view(request: HttpRequest, actor_id: int):
    actor = get_object_or_404(Actor, pk=actor_id)

    if request.method == "POST":
        name = actor.name
        actor.delete()
        messages.success(request, f"{name} was deleted.")
        return redirect("actors:all_actors_view")

    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})