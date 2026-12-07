
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib import messages

from .models import Actor
from .forms import ActorForm


def manage_actors(request):
    actors = Actor.objects.all().order_by('name')

    return render(request, 'actors/manage_actors.html', {
        'actors': actors
    })


def add_actor(request):
    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES)

        if form.is_valid():
            actor = form.save()

            messages.success(
                request,
                f'"{actor.name}" has been added successfully!'
            )

            return redirect('manage_actors')

        messages.error(
            request,
            'Please correct the errors in the form.'
        )

    else:
        form = ActorForm()

    return render(request, 'actors/actor_form.html', {
        'form': form,
        'page_title': 'Add New Actor'
    })


def edit_actor(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':
        form = ActorForm(
            request.POST,
            request.FILES,
            instance=actor
        )

        if form.is_valid():
            actor = form.save()

            messages.success(
                request,
                f'"{actor.name}" has been updated successfully!'
            )

            return redirect('manage_actors')

        messages.error(
            request,
            'Please correct the errors in the form.'
        )

    else:
        form = ActorForm(instance=actor)

    return render(request, 'actors/actor_form.html', {
        'form': form,
        'page_title': 'Edit Actor'
    })


def delete_actor(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':
        actor_name = actor.name
        actor.delete()

        messages.success(
            request,
            f'"{actor_name}" has been deleted successfully!'
        )

        return redirect('manage_actors')

    return render(request, 'actors/confirm_delete.html', {
        'actor': actor
    })


def actor_detail(request, actor_id):
    actor = get_object_or_404(
        Actor.objects.prefetch_related('movies'),
        id=actor_id
    )

    return render(request, 'actors/actor_detail.html', {
        'actor': actor,
    })


def all_actors(request):
    actors = Actor.objects.all().order_by('name')

    search_query = request.GET.get('search', '').strip()

    if search_query:
        actors = actors.filter(name__icontains=search_query)

    paginator = Paginator(actors, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'actors/all_actors.html', {
        'actors': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
    })
