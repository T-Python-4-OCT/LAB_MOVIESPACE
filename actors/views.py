from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Count, Avg
from .models import Actor
from .forms import ActorForm

ACTORS_PER_PAGE = 6


def deny_without_perm(request: HttpRequest, perm: str, message: str):
    if not request.user.is_authenticated:
        messages.error(request, "Log in to continue.")
        return redirect_to_login(request.get_full_path())

    if not request.user.has_perm(perm):
        messages.error(request, message)
        return redirect("actors:all_actors")

    return None


def all_actors(request: HttpRequest):
    q = request.GET.get("q", "").strip()

    actors = Actor.objects.annotate(movie_count=Count("movies")).order_by("name")

    if q:
        actors = actors.filter(name__icontains=q)

    paginator = Paginator(actors, ACTORS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "actors/all_actors.html", {
        "page_obj": page_obj,
        "query_string": params.urlencode(),
        "q": q,
    })


def actor_detail(request: HttpRequest, actor_id: int):
    actor = Actor.objects.filter(id=actor_id).first()
    if actor is None:
        messages.error(request, "That actor doesn't exist.")
        return redirect("actors:all_actors")

    movies = actor.movies.annotate(avg_score=Avg("reviews__score")).order_by("-release_year")

    return render(request, "actors/actor_detail.html", {
        "actor": actor,
        "movies": movies,
    })


def add_actor(request: HttpRequest):
    denied = deny_without_perm(request, "actors.add_actor", "You don't have permission to add actors.")
    if denied:
        return denied

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            messages.success(request, f"{actor.name} was added.")
            return redirect("actors:actor_detail", actor_id=actor.id)
        messages.error(request, "The actor wasn't saved. Check the fields below.")
    else:
        form = ActorForm()

    return render(request, "actors/actor_form.html", {
        "form": form,
        "is_edit": False,
    })


def update_actor(request: HttpRequest, actor_id: int):
    denied = deny_without_perm(request, "actors.change_actor", "You don't have permission to edit actors.")
    if denied:
        return denied

    actor = Actor.objects.filter(id=actor_id).first()
    if actor is None:
        messages.error(request, "That actor doesn't exist.")
        return redirect("actors:all_actors")

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            messages.success(request, f"{actor.name} was updated.")
            return redirect("actors:actor_detail", actor_id=actor.id)
        messages.error(request, "Your changes weren't saved. Check the fields below.")
    else:
        form = ActorForm(instance=actor)

    return render(request, "actors/actor_form.html", {
        "form": form,
        "actor": actor,
        "is_edit": True,
    })


def delete_actor(request: HttpRequest, actor_id: int):
    denied = deny_without_perm(request, "actors.delete_actor", "You don't have permission to delete actors.")
    if denied:
        return denied

    actor = Actor.objects.filter(id=actor_id).first()
    if actor is None:
        messages.error(request, "That actor doesn't exist.")
        return redirect("actors:all_actors")

    if request.method == "POST":
        name = actor.name
        actor.delete()
        messages.success(request, f"{name} was deleted.")
        return redirect("actors:all_actors")

    return render(request, "actors/actor_confirm_delete.html", {
        "actor": actor,
    })