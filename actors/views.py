from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import permission_required
from .forms import ActorForm
from .models import Actor

ACTORS_PER_PAGE = 3


def actor_list(request):
    query = request.GET.get('q', '').strip()
    actors = Actor.objects.annotate(movie_count=Count('movies')).order_by('name')

    if query:
        actors = actors.filter(name__icontains=query)

    paginator = Paginator(actors, ACTORS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'actors/actor_list.html', {
        'actors': page_obj,
        'page_obj': page_obj,
        'page_range': paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1),
        'query': query,
    })


def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    movies = actor.movies.annotate(avg_score=Avg('reviews__score')).order_by('-release_year')

    return render(request, 'actors/actor_detail.html', {
        'actor': actor,
        'movies': movies,
    })


@permission_required('actors.add_actor', 'actors:actor_list')
def actor_create(request):
    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            messages.success(request, f'{actor.name} was added.')
            return redirect('actors:actor_detail', actor_id=actor.id)
        messages.error(request, 'The actor was not saved. Please fix the fields marked below.')
    else:
        form = ActorForm()

    return render(request, 'actors/actor_form.html', {
        'form': form,
        'title': 'Add Actor',
    })


@permission_required('actors.change_actor', 'actors:actor_list')
def actor_update(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    old_avatar = actor.avatar.name

    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            # A new avatar was uploaded: remove the old file from media/
            if 'avatar' in form.changed_data:
                actor.avatar.storage.delete(old_avatar)
            messages.success(request, f'{actor.name} was updated.')
            return redirect('actors:actor_detail', actor_id=actor.id)
        messages.error(request, 'Your changes were not saved. Please fix the fields marked below.')
    else:
        form = ActorForm(instance=actor)

    return render(request, 'actors/actor_form.html', {
        'form': form,
        'title': 'Edit Actor',
        'actor': actor,
    })


@permission_required('actors.delete_actor', 'actors:actor_list')
def actor_delete(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':
        name = actor.name
        actor.avatar.delete(save=False)
        actor.delete()
        messages.success(request, f'{name} was deleted.')
        return redirect('actors:actor_list')

    return render(request, 'actors/actor_confirm_delete.html', {'actor': actor})
