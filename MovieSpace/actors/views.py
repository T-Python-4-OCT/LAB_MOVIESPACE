from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import staff_required

from movies.models import Movie

from .forms import ActorForm
from .models import Actor


def actor_list(request):
    query = request.GET.get("q", "").strip()
    actors = Actor.objects.annotate(movie_count=Count("movies", distinct=True)).order_by(
        "name"
    )
    if query:
        actors = actors.filter(name__icontains=query)
    page_obj = Paginator(actors, 6).get_page(request.GET.get("page"))
    return render(
        request,
        "actors/actor_list.html",
        {
            "actors": page_obj.object_list,
            "page_obj": page_obj,
            "page_range": page_obj.paginator.get_elided_page_range(
                page_obj.number, on_each_side=1, on_ends=1
            ),
            "query": query,
        },
    )


def actor_detail(request, pk):
    actor = get_object_or_404(
        Actor.objects.prefetch_related(
            Prefetch(
                "movies",
                queryset=Movie.objects.prefetch_related("movie_categories").annotate(
                    average_review_score=Avg("reviews__score")
                ),
            ),
        ),
        pk=pk,
    )
    return render(request, "actors/actor_detail.html", {"actor": actor})


@staff_required
def actor_create(request):
    form = ActorForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
    )
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        messages.success(request, f"“{actor.name}” was added to the cast.")
        return redirect("actor_detail", pk=actor.pk)
    return render(
        request,
        "actors/actor_form.html",
        {"form": form, "page_title": "Add an actor", "submit_label": "Create actor"},
    )


@staff_required
def actor_update(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    form = ActorForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
        instance=actor,
    )
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        messages.success(request, f"Changes to “{actor.name}” were saved.")
        return redirect("actor_detail", pk=actor.pk)
    return render(
        request,
        "actors/actor_form.html",
        {
            "form": form,
            "actor": actor,
            "page_title": "Edit actor",
            "submit_label": "Save changes",
        },
    )


@staff_required
def actor_delete(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    if request.method == "POST":
        name = actor.name
        actor.delete()
        messages.success(request, f"“{name}” was deleted from the cast.")
        return redirect("actor_list")
    return render(
        request,
        "actors/confirm_delete.html",
        {
            "item": actor,
            "item_type": "actor",
            "cancel_url": "actor_detail",
            "cancel_pk": actor.pk,
        },
    )
