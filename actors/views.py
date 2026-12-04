from django.shortcuts import render, redirect, get_object_or_404
from .models import Actor
from .forms import ActorForm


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
    movies = actor.movies.all().order_by('-release_year')

    return render(request, 'actors/actor_detail.html', {
        'actor': actor,
        'movies': movies,
    })


def actor_create(request):
    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            return redirect('actors:actor_detail', actor_id=actor.id)
    else:
        form = ActorForm()

    return render(request, 'actors/actor_form.html', {
        'form': form,
        'title': 'Add Actor',
    })


def actor_update(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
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
        actor.delete()
        return redirect('actors:actor_list')

    return render(request, 'actors/actor_confirm_delete.html', {'actor': actor})
