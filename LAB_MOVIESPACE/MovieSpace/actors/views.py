from django.shortcuts import render, redirect, get_object_or_404
from .models import Actor
from .forms import ActorForm


# All Actors
def all_actors(request):

    actors = Actor.objects.all().order_by('name')

    search = request.GET.get('search', '').strip()

    if search:
        actors = actors.filter(name__icontains=search)

    return render(request, 'actors/all_actors.html', {
        'actors': actors,
        'search': search
    })


# Add Actor
def add_actor(request):

    error = None

    if request.method == 'POST':

        form = ActorForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            form.save()

            return redirect('all_actors')

        else:
            error = "Please check the actor information."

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


# Update Actor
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

            form.save()

            return redirect(
                'actor_detail',
                actor_id=actor.id
            )

        else:
            error = "Please check the actor information."

    else:

        form = ActorForm(instance=actor)

    return render(request, 'actors/update_actor.html', {
        'actor': actor,
        'form': form,
        'error': error
    })

# Delete Actor
def delete_actor(request, actor_id):

    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':

        actor.delete()

        return redirect('all_actors')

    return render(request, 'actors/delete_actor.html', {
        'actor': actor
    })