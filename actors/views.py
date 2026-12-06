from django.shortcuts import get_object_or_404, redirect, render
from .forms import ActorForm
from .models import Actor


def actor_list(request):
    actors = Actor.objects.prefetch_related("movies").all()
    query = request.GET.get("q", "").strip()
    if query:
        actors = actors.filter(name__icontains=query)
    return render(request, "actors/actor_list.html", {
        "actors": actors,
        "query": query,
    })


def actor_detail(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    movies = actor.movies.all()
    return render(request, "actors/actor_detail.html", {
        "actor": actor,
        "movies": movies,
    })


def actor_create(request):
    form = ActorForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        return redirect("actors:detail", pk=actor.pk)
    return render(request, "actors/actor_form.html", {"form": form, "page_title": "Add Actor"})


def actor_edit(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    form = ActorForm(request.POST or None, request.FILES or None, instance=actor)
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        return redirect("actors:detail", pk=actor.pk)
    return render(request, "actors/actor_form.html", {
        "form": form,
        "actor": actor,
        "page_title": f"Edit {actor.name}",
    })


def actor_delete(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    if request.method == "POST":
        actor.delete()
        return redirect("actors:list")
    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})
