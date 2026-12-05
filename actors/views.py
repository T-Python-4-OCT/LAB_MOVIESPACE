from django.shortcuts import redirect, render
from .models import Actor
from .forms import ActorForm
from django.shortcuts import get_object_or_404, redirect, render
# Create your views here.
def all_actors(request):
    search_query = request.GET.get("q", "").strip()
    actors = Actor.objects.all().order_by("name")

    if search_query:
        actors = actors.filter(name__icontains=search_query)

    return render(
        request,
        "actors/all_actors.html",
        {
            "actors": actors,
            "search_query": search_query,
        },
    )

def actor_create(request):
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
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
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            return redirect("actor_detail", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    return render(
        request,
        "actors/actor_form.html",
        {"form": form, "actor": actor},
    )

def actor_delete(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == "POST":
        actor.delete()
        return redirect("all_actors")

    return render(
        request,
        "actors/actor_confirm_delete.html",
        {"actor": actor},
    )