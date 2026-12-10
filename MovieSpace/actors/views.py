from django.shortcuts import render, redirect, get_object_or_404
from .models import Actor
from .forms import ActorForm
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import permission_required


def all_actors(request):
    actors = Actor.objects.all().order_by('id')
    search = request.GET.get('search', '')

    if search:
        actors = actors.filter(name__icontains=search)

    paginator = Paginator(actors, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'actors/all_actors.html', {
        'actors': page_obj,
        'page_obj': page_obj,
        'search': search
    })


def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    return render(request, 'actors/actor_detail.html', {
        'actor': actor
    })


@permission_required('actors.add_actor', raise_exception=True)
def add_actor(request):
    form = ActorForm()

    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, 'Actor added successfully!')
            return redirect('actors:all_actors')

    return render(request, 'actors/add_actor.html', {
        'form': form
    })


@permission_required('actors.change_actor', raise_exception=True)
def edit_actor(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    form = ActorForm(instance=actor)

    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES, instance=actor)

        if form.is_valid():
            form.save()
            messages.success(request, 'Actor updated successfully!')
            return redirect('actors:actor_detail', actor_id=actor.id)

    return render(request, 'actors/edit_actor.html', {
        'form': form,
        'actor': actor
    })


@permission_required('actors.delete_actor', raise_exception=True)
def delete_actor(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':
        actor.delete()
        messages.success(request, 'Actor deleted successfully!')
        return redirect('actors:all_actors')

    return render(request, 'actors/delete_actor.html', {
        'actor': actor
    })