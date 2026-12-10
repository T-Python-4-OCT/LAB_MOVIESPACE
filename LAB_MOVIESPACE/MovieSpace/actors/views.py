from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required

from .models import Actor
from .forms import ActorForm


# All Actors
def all_actors(request):

    actors = Actor.objects.all().order_by('name', 'id')

    search = request.GET.get('search', '').strip()

    if search:
        actors = actors.filter(name__icontains=search)

    # Pagination
    paginator = Paginator(actors, 3)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    # Keep Search During Pagination
    query_params = request.GET.copy()
    query_params.pop('page', None)

    return render(request, 'actors/all_actors.html', {
        'actors': page_obj,
        'page_obj': page_obj,
        'query_params': query_params.urlencode(),
        'search': search
    })


# Add Actor - Editors Only
@login_required(login_url='login')
@permission_required('actors.add_actor', raise_exception=True)
def add_actor(request):

    error = None

    if request.method == 'POST':

        form = ActorForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            actor = form.save()

            messages.success(
                request,
                f'{actor.name} was added successfully!'
            )

            return redirect('all_actors')

        else:

            error = "Please check the actor information."

            messages.error(request, error)

    else:

        form = ActorForm()

    return render(request, 'actors/add_actor.html', {
        'form': form,
        'error': error
    })


# Actor Details
def actor_detail(request, actor_id):

    actor = get_object_or_404(Actor, id=actor_id)

    movies = actor.movies.all()

    return render(request, 'actors/actor_detail.html', {
        'actor': actor,
        'movies': movies
    })


# Update Actor - Editors Only
@login_required(login_url='login')
@permission_required('actors.change_actor', raise_exception=True)
def update_actor(request, actor_id):

    actor = get_object_or_404(Actor, id=actor_id)

    error = None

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
                f'{actor.name} was updated successfully!'
            )

            return redirect(
                'actor_detail',
                actor_id=actor.id
            )

        else:

            error = "Please check the actor information."

            messages.error(request, error)

    else:

        form = ActorForm(instance=actor)

    return render(request, 'actors/update_actor.html', {
        'actor': actor,
        'form': form,
        'error': error
    })


# Delete Actor - Editors Only
@login_required(login_url='login')
@permission_required('actors.delete_actor', raise_exception=True)
def delete_actor(request, actor_id):

    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':

        actor_name = actor.name

        actor.delete()

        messages.success(
            request,
            f'{actor_name} was deleted successfully!'
        )

        return redirect('all_actors')

    return render(request, 'actors/delete_actor.html', {
        'actor': actor
    })