from django.shortcuts import get_object_or_404, render
from .models import Actor


def actor_detail(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    movies = actor.movies.all()
    return render(request, "actors/actor_detail.html", {
        "actor": actor,
        "movies": movies,
    })