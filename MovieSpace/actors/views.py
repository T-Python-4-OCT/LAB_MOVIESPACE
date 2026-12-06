from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpRequest
from .models import Actor
from .forms import ActorForm


def all_actors_view(request: HttpRequest):

    query = request.GET.get("q", "").strip()
    actors = Actor.objects.order_by("name")
    if query:
        actors = actors.filter(name__icontains=query)

    return render(request, "actors/all_actors.html", {"actors": actors, "query": query})


def actor_detail_view(request: HttpRequest, actor_id: int):

    actor = get_object_or_404(Actor, pk=actor_id)
    movies = actor.movies.order_by("-release_year")

    return render(request, "actors/actor_detail.html", {"actor": actor, "movies": movies})


def add_actor_view(request: HttpRequest):

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            return redirect("actors:actor_detail_view", actor_id=actor.id)
    else:
        form = ActorForm()

    return render(request, "actors/actor_form.html", {"form": form, "title": "Add Actor"})



def update_actor_view(request: HttpRequest, actor_id: int):

    actor = get_object_or_404(Actor, pk=actor_id)

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            return redirect("actors:actor_detail_view", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    return render(request, "actors/actor_form.html", {"form": form, "title": "Edit Actor", "actor": actor})


def delete_actor_view(request: HttpRequest, actor_id: int):

    actor = get_object_or_404(Actor, pk=actor_id)

    if request.method == "POST":
        actor.delete()
        return redirect("actors:all_actors_view")

    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})
