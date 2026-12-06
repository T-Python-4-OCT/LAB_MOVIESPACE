from django.contrib import messages
from django.db.models import Count
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _

from .forms import ActorForm
from .models import Actor


def actor_list_view(request: HttpRequest) -> HttpResponse:
    query = request.GET.get("q", "").strip()
    actors = Actor.objects.annotate(movie_count=Count("movies"))

    if query:
        actors = actors.filter(name__icontains=query)

    return render(request, "actors/actor_list.html", {"actors": actors, "query": query})


def actor_detail_view(request: HttpRequest, actor_id: int) -> HttpResponse:
    actor = get_object_or_404(Actor, pk=actor_id)
    return render(request, "actors/actor_detail.html", {"actor": actor, "movies": actor.movies.all()})


def actor_create_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            messages.success(request, _("%(name)s was added.") % {"name": actor.name})
            return redirect("actors:actor_detail", actor_id=actor.id)
        messages.error(request, _("Please fix the errors below."))
    else:
        form = ActorForm()

    return render(request, "actors/actor_form.html", {"form": form, "is_edit": False})


def actor_update_view(request: HttpRequest, actor_id: int) -> HttpResponse:
    actor = get_object_or_404(Actor, pk=actor_id)

    if request.method == "POST":
        old_avatar = actor.avatar.name
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            actor = form.save()
            if old_avatar and old_avatar != actor.avatar.name:
                actor.avatar.storage.delete(old_avatar)
            messages.success(request, _("%(name)s was updated.") % {"name": actor.name})
            return redirect("actors:actor_detail", actor_id=actor.id)
        messages.error(request, _("Please fix the errors below."))
    else:
        form = ActorForm(instance=actor)

    return render(request, "actors/actor_form.html", {"form": form, "actor": actor, "is_edit": True})


def actor_delete_view(request: HttpRequest, actor_id: int) -> HttpResponse:
    actor = get_object_or_404(Actor, pk=actor_id)

    if request.method == "POST":
        name = actor.name
        avatar = actor.avatar
        actor.delete()
        if avatar:
            avatar.storage.delete(avatar.name)
        messages.success(request, _("%(name)s was deleted.") % {"name": name})
        return redirect("actors:actor_list")

    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})
