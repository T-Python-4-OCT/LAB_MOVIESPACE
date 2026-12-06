from django.shortcuts import get_object_or_404, render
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
