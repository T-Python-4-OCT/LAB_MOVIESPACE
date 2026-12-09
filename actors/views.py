from django.shortcuts import render, redirect
from .models import Actor
from .forms import ActorForm
from django.contrib import messages
from django.core.paginator import Paginator


def actor_list_view(request):
    query = request.GET.get("q", "")
    actors = Actor.objects.order_by("name")

    if query:
        actors = actors.filter(name__icontains=query)

    paginator = Paginator(actors, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "query": query,
    }
    return render(request, "actors/actor_list.html", context)


def actor_detail_view(request, actor_id):
    actor = Actor.objects.get(id=actor_id)
    movies = actor.movies.all()

    context = {
        "actor": actor,
        "movies": movies,
    }
    return render(request, "actors/actor_detail.html", context)


def actor_add_view(request):
    if not request.user.is_staff:
        return redirect("movies:home")

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Actor added successfully!")
            return redirect("actors:actor_list")
    else:
        form = ActorForm()

    context = {
        "form": form,
        "page_title": "Add Actor",
    }
    return render(request, "actors/actor_form.html", context)


def actor_edit_view(request, actor_id):
    if not request.user.is_staff:
        return redirect("movies:home")

    actor = Actor.objects.get(id=actor_id)

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            messages.success(request, "Actor updated successfully!")
            return redirect("actors:actor_detail", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    context = {
        "form": form,
        "actor": actor,
        "page_title": "Edit Actor",
    }
    return render(request, "actors/actor_form.html", context)


def actor_delete_view(request, actor_id):
    if not request.user.is_staff:
        return redirect("movies:home")

    actor = Actor.objects.get(id=actor_id)

    if request.method == "POST":
        actor.delete()
        messages.success(request, "Actor deleted successfully!")
        return redirect("actors:actor_list")

    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})