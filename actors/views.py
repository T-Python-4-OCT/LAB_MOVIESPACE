from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from .forms import ActorForm
from .models import Actor


def actor_list(request):
    query = request.GET.get('q', '').strip()
    actors = Actor.objects.all().order_by('name')

    if query:
        actors = actors.filter(name__icontains=query)

    return render(request, 'actors/actor_list.html', {
        'actors': actors,
        'query': query,
    })


def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    return render(request, 'actors/actor_detail.html', {
        'actor': actor,
        'movies': actor.movies.all().order_by('-release_year'),
    })


def actor_create(request):
    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            messages.success(request, f'{actor.name} was added.')
            return redirect('actors:actor_detail', actor_id=actor.id)
    else:
        form = ActorForm()

    return render(request, 'actors/actor_form.html', {
        'form': form,
        'title': 'Add Actor',
    })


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
    else:
        form = ActorForm(instance=actor)

    return render(request, 'actors/actor_form.html', {
        'form': form,
        'title': 'Edit Actor',
        'actor': actor,
    })


def actor_delete(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':
        name = actor.name
        actor.avatar.delete(save=False)
        actor.delete()
        messages.success(request, f'{name} was deleted.')
        return redirect('actors:actor_list')

    return render(request, 'actors/actor_confirm_delete.html', {'actor': actor})
