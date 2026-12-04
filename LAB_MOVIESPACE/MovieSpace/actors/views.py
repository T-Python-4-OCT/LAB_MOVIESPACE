from django.shortcuts import render, redirect, get_object_or_404
from .models import Actor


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

        name = request.POST.get('name', '').strip()
        bio = request.POST.get('bio', '').strip()
        avatar = request.FILES.get('avatar')

        if not name or not bio or not avatar:
            error = "Please fill in all fields and upload an avatar."

        else:

            Actor.objects.create(
                name=name,
                bio=bio,
                avatar=avatar
            )

            return redirect('all_actors')

    return render(request, 'actors/add_actor.html', {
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

        name = request.POST.get('name', '').strip()
        bio = request.POST.get('bio', '').strip()
        avatar = request.FILES.get('avatar')

        if not name or not bio:
            error = "Name and bio are required."

        else:

            actor.name = name
            actor.bio = bio

            if avatar:
                actor.avatar = avatar

            actor.save()

            return redirect('actor_detail', actor_id=actor.id)

    return render(request, 'actors/update_actor.html', {
        'actor': actor,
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