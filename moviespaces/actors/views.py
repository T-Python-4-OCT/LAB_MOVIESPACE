"""Views of the actors app: all actors (search), details, add, edit, delete."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from actors.forms import ActorForm, ActorSearchForm
from actors.models import Actor
from movies.queries import actors_with_scores, movies_with_scores


def all_actors(request: HttpRequest) -> HttpResponse:
    """/actors/?q=tom -> part of the name, any capital letters."""
    form = ActorSearchForm(request.GET)
    # order_by again: Meta.ordering is not used in queries with annotate(Count(...))
    actors = actors_with_scores()
    q = ""
    if form.is_valid():
        q = form.cleaned_data["q"].strip()
        if q:
            actors = actors.filter(name__icontains=q)
    page_obj = Paginator(actors, 6).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "actors/all_actors.html", {
        "form": form, "actors": page_obj.object_list, "page_obj": page_obj,
        "total_results": page_obj.paginator.count, "query_string": query.urlencode(), "q": q,
    })


def actor_detail(request: HttpRequest, actor_id: int) -> HttpResponse:
    actor = get_object_or_404(actors_with_scores(), id=actor_id)
    movies = movies_with_scores().filter(cast=actor)
    return render(request, "actors/actor_detail.html", {"actor": actor, "movies": movies})


@login_required
@permission_required("actors.add_actor", raise_exception=True)
def add_actor(request: HttpRequest) -> HttpResponse:
    form = ActorForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        messages.success(request, f"{actor.name} was added.")
        return redirect("actors:detail", actor_id=actor.id)
    return render(request, "actors/actor_form.html", {"form": form})


@login_required
@permission_required("actors.change_actor", raise_exception=True)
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


@login_required
@permission_required("actors.delete_actor", raise_exception=True)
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
