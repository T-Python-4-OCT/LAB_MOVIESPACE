
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect

from .models import Actor
from .forms import ActorForm
from users.decorators import admin_required


def actor_list(request):
    query = request.GET.get("q", request.GET.get("search", "")).strip()

    actors = Actor.objects.all()

    if query:
        actors = actors.filter(name__icontains=query)

    actors = actors.order_by("name", "id")

    paginator = Paginator(actors, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    page_params = request.GET.copy()
    page_params.pop("page", None)

    context = {
        "actors": page_obj,
        "page_obj": page_obj,
        "query": query,
        "search_query": query,
        "search": query,
        "page_query": page_params.urlencode(),
    }

    return render(request, "actors/actor_list.html", context)


def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    movies = actor.movies.all()

    return render(
        request,
        "actors/actor_detail.html",
        {
            "actor": actor,
            "movies": movies,
        }
    )


@admin_required
def actor_create(request):
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)

        if form.is_valid():
            actor = form.save()
            messages.success(request, "Actor added successfully.")
            return redirect("actors:detail", actor_id=actor.id)
    else:
        form = ActorForm()

    return render(
        request,
        "actors/actor_form.html",
        {
            "form": form,
            "is_edit": False,
        }
    )


@admin_required
def actor_update(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        form = ActorForm(
            request.POST,
            request.FILES,
            instance=actor
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Actor updated successfully.")
            return redirect("actors:detail", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    return render(
        request,
        "actors/actor_form.html",
        {
            "form": form,
            "actor": actor,
            "is_edit": True,
        }
    )


@admin_required
def actor_delete(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        actor.delete()
        messages.success(request, "Actor deleted successfully.")
        return redirect("actors:list")

    return render(
        request,
        "actors/actor_confirm_delete.html",
        {"actor": actor}
    )
