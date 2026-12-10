from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Avg, Count
from .models import Actor
from .forms import ActorForm


def all_actors_view(request: HttpRequest):

    query = request.GET.get("q", "").strip()
    actors = Actor.objects.annotate(movies_count=Count("movies")).order_by("name")
    if query:
        actors = actors.filter(name__icontains=query)

    paginator = Paginator(actors, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "actors/all_actors.html", {"page_obj": page_obj, "query": query})


def actor_detail_view(request: HttpRequest, actor_id: int):

    try:
        actor = Actor.objects.get(pk=actor_id)
    except Actor.DoesNotExist:
        return render(request, "404.html", status=404)

    movies = actor.movies.annotate(avg_score=Avg("reviews__score")).order_by("-release_year")

    return render(request, "actors/actor_detail.html", {"actor": actor, "movies": movies})


def add_actor_view(request: HttpRequest):

    if not (request.user.is_staff and request.user.has_perm("actors.add_actor")):
        messages.warning(request, "You don't have permission to add actors.")
        return redirect("actors:all_actors_view")

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            messages.success(request, f"{actor.name} was added.")
            return redirect("actors:actor_detail_view", actor_id=actor.id)
        messages.error(request, "The actor was not added. Fix the errors below.")
    else:
        form = ActorForm()

    return render(request, "actors/actor_form.html", {"form": form, "title": "Add Actor"})


def update_actor_view(request: HttpRequest, actor_id: int):

    if not (request.user.is_staff and request.user.has_perm("actors.change_actor")):
        messages.warning(request, "You don't have permission to edit actors.")
        return redirect("actors:actor_detail_view", actor_id=actor_id)

    try:
        actor = Actor.objects.get(pk=actor_id)
    except Actor.DoesNotExist:
        return render(request, "404.html", status=404)

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            messages.success(request, f"{actor.name} was updated.")
            return redirect("actors:actor_detail_view", actor_id=actor.id)
        messages.error(request, "The actor was not updated. Fix the errors below.")
    else:
        form = ActorForm(instance=actor)

    return render(request, "actors/actor_form.html", {"form": form, "title": "Edit Actor", "actor": actor})


def delete_actor_view(request: HttpRequest, actor_id: int):

    if not (request.user.is_staff and request.user.has_perm("actors.delete_actor")):
        messages.warning(request, "You don't have permission to delete actors.")
        return redirect("actors:actor_detail_view", actor_id=actor_id)

    try:
        actor = Actor.objects.get(pk=actor_id)
    except Actor.DoesNotExist:
        return render(request, "404.html", status=404)

    if request.method == "POST":
        actor.delete()
        messages.success(request, f"{actor.name} was deleted.")
        return redirect("actors:all_actors_view")

    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})