from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.db.models import Count, Avg
from .models import Actor
from .forms import ActorForm


def all_actors(request: HttpRequest):
    q = request.GET.get("q", "").strip()

    actors = Actor.objects.annotate(movie_count=Count("movies")).order_by("name")

    if q:
        actors = actors.filter(name__icontains=q)

    return render(request, "actors/all_actors.html", {
        "actors": actors,
        "q": q,
    })


def actor_detail(request: HttpRequest, actor_id: int):
    actor = Actor.objects.filter(id=actor_id).first()
    if actor is None:
        return redirect("actors:all_actors")

    movies = actor.movies.annotate(avg_score=Avg("reviews__score")).order_by("-release_year")

    return render(request, "actors/actor_detail.html", {
        "actor": actor,
        "movies": movies,
    })


def add_actor(request: HttpRequest):
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            return redirect("actors:actor_detail", actor_id=actor.id)
    else:
        form = ActorForm()

    return render(request, "actors/actor_form.html", {
        "form": form,
        "is_edit": False,
    })


def update_actor(request: HttpRequest, actor_id: int):
    actor = Actor.objects.filter(id=actor_id).first()
    if actor is None:
        return redirect("actors:all_actors")

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            return redirect("actors:actor_detail", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    return render(request, "actors/actor_form.html", {
        "form": form,
        "actor": actor,
        "is_edit": True,
    })


def delete_actor(request: HttpRequest, actor_id: int):
    actor = Actor.objects.filter(id=actor_id).first()
    if actor is None:
        return redirect("actors:all_actors")

    if request.method == "POST":
        actor.delete()
        return redirect("actors:all_actors")

    return render(request, "actors/actor_confirm_delete.html", {
        "actor": actor,
    })