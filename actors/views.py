from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Prefetch
from movies.models import Movie
from django.shortcuts import get_object_or_404, render, redirect
from django.views.decorators.http import require_http_methods, require_safe
from .models import Actor
from .forms import ActorForm


@require_safe
def actor_list(request):
    q = request.GET.get('q', '').strip()
    actors = Actor.objects.annotate(movie_count=Count('movies')).order_by('name', 'pk')
    if q:
        actors = actors.filter(name__icontains=q)
    page = Paginator(actors, 6).get_page(request.GET.get('page'))
    return render(request, 'actors/list.html', {'actors': page.object_list, 'page': page, 'q': q})


@require_safe
def actor_detail(request, pk):
    filmography = Movie.objects.annotate(average_score=Avg('reviews__score'))
    actor = get_object_or_404(Actor.objects.prefetch_related(Prefetch('movies', queryset=filmography)), pk=pk)
    return render(request, 'actors/detail.html', {'actor': actor})


@login_required
@permission_required('actors.add_actor', raise_exception=True)
@require_http_methods(['GET', 'HEAD', 'POST'])
def actor_create(request):
    form = ActorForm(request.POST if request.method == "POST" else None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        actor = form.save()
        messages.success(request, f"Added {actor}.")
        return redirect(actor)
    return render(request, 'actors/form.html', {'form': form, 'heading': 'Add an actor'})


@login_required
@permission_required('actors.change_actor', raise_exception=True)
@require_http_methods(['GET', 'HEAD', 'POST'])
def actor_edit(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    form = ActorForm(request.POST if request.method == "POST" else None, request.FILES or None, instance=actor)
    if request.method == 'POST' and form.is_valid():
        actor = form.save()
        messages.success(request, f"Updated {actor}.")
        return redirect(actor)
    return render(
        request,
        'actors/form.html',
        {
            'form': form,
            'actor': actor,
            'heading': 'Edit actor',
        },
    )


@login_required
@permission_required('actors.delete_actor', raise_exception=True)
@require_http_methods(['GET', 'HEAD', 'POST'])
def actor_delete(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    if request.method == 'POST':
        actor.delete()
        messages.success(request, f"Deleted {actor}.")
        return redirect('actors:list')
    return render(request, 'shared/confirm_delete.html', {'object': actor, 'kind': 'actor'})
