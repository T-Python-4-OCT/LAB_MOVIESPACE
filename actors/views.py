from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.core.paginator import Paginator
from .forms import ActorForm
from .models import Actor


def actor_list(request):
    actors = Actor.objects.prefetch_related("movies").order_by("name")
    query = request.GET.get("q", "").strip()
    if query:
        actors = actors.filter(name__icontains=query)
    query_params = request.GET.copy()
    query_params.pop("page", None)
    actors_page = Paginator(actors, 6).get_page(request.GET.get("page"))
    return render(request, "actors/actor_list.html", {
        "actors": actors_page,
        "query": query,
        "pagination_query": query_params.urlencode(),
    })



def actor_detail(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    movies = actor.movies.all()
    return render(request, "actors/actor_detail.html", {
        "actor": actor,
        "movies": movies,
    })


@permission_required("actors.add_actor", raise_exception=True)
def actor_create(request):
    form = ActorForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        messages.success(request, f"{actor.name} was added successfully.")
        return redirect("actors:detail", pk=actor.pk)
    return render(request, "actors/actor_form.html", {"form": form, "page_title": "Add Actor"})

@permission_required("actors.change_actor", raise_exception=True)
def actor_edit(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    form = ActorForm(request.POST or None, request.FILES or None, instance=actor)
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        messages.success(request, f"{actor.name} was updated successfully.")
        return redirect("actors:detail", pk=actor.pk)
    return render(request, "actors/actor_form.html", {
        "form": form,
        "actor": actor,
        "page_title": f"Edit {actor.name}",
    })

@permission_required("actors.delete_actor", raise_exception=True)
def actor_delete(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    if request.method == "POST":
        name = actor.name
        actor.delete()
        messages.success(request, f"{name} was deleted successfully.")
        return redirect("actors:list")
    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})

