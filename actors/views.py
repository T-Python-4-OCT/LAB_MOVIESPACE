from django.core.paginator import Paginator
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ActorForm
from .models import Actor


def all_actors(request):
    search_query = request.GET.get("q", "").strip()
    actors = Actor.objects.all().order_by("name")

    if search_query:
        actors = actors.filter(name__icontains=search_query)

    paginator = Paginator(actors, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "actors": page_obj,
        "page_obj": page_obj,
        "search_query": search_query,
        "querystring": query_params.urlencode(),
    }

    return render(request, "actors/all_actors.html", context)


def actor_create(request):
    if not request.user.is_authenticated:
        return redirect("accounts:signin")
    if not request.user.has_perm("actors.add_actor"):
        raise PermissionDenied

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Actor added successfully.")
            return redirect("all_actors")
    else:
        form = ActorForm()

    return render(request, "actors/actor_form.html", {"form": form})


def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    movies = actor.movies.all()

    return render(
        request,
        "actors/actor_detail.html",
        {
            "actor": actor,
            "movies": movies,
        },
    )


def actor_update(request, actor_id):
    if not request.user.is_authenticated:
        return redirect("accounts:signin")
    if not request.user.has_perm("actors.change_actor"):
        raise PermissionDenied

    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            messages.success(request, "Actor updated successfully.")
            return redirect("actor_detail", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    return render(
        request,
        "actors/actor_form.html",
        {"form": form, "actor": actor},
    )


def actor_delete(request, actor_id):
    if not request.user.is_authenticated:
        return redirect("accounts:signin")
    if not request.user.has_perm("actors.delete_actor"):
        raise PermissionDenied

    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        actor.delete()
        messages.success(request, "Actor deleted successfully.", extra_tags="deleted")
        return redirect("all_actors")

    return render(
        request,
        "actors/actor_confirm_delete.html",
        {"actor": actor},
    )
