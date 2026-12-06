from django.http import HttpRequest
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ActorForm
from .models import Actor


def all_actors_view(request: HttpRequest):
    search = request.GET.get("search", "").strip()
    actors = Actor.objects.all().order_by("name")

    if search:
        actors = actors.filter(name__icontains=search)

    context = {
        "actors": actors,
        "search": search,
    }
    return render(request, "actors/all_actors.html", context)


def new_actor_view(request: HttpRequest):
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            return redirect("actors:actor_detail_view", actor_id=actor.id)
    else:
        form = ActorForm()

    context = {
        "form": form,
        "title": "Add Actor",
        "button": "Add Actor",
    }
    return render(request, "actors/actor_form.html", context)


def actor_detail_view(request: HttpRequest, actor_id: int):
    actor = get_object_or_404(Actor, id=actor_id)
    movies = actor.movies.all().order_by("-release_year")

    context = {
        "actor": actor,
        "movies": movies,
    }
    return render(request, "actors/actor_detail.html", context)


def update_actor_view(request: HttpRequest, actor_id: int):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            return redirect("actors:actor_detail_view", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    context = {
        "form": form,
        "actor": actor,
        "title": "Edit Actor",
        "button": "Save Changes",
    }
    return render(request, "actors/actor_form.html", context)


def delete_actor_view(request: HttpRequest, actor_id: int):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        actor.delete()
        return redirect("actors:all_actors_view")

    context = {
        "actor": actor,
    }
    return render(request, "actors/actor_delete.html", context)
