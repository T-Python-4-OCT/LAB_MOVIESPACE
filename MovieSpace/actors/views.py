
from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Count, Avg
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required, permission_required

from .form import ActorForm
from actors.models import Actor
from movies.models import Movie, Review


# Superuser Permission
def superuser_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return redirect('login')

        if not request.user.is_superuser:
            return HttpResponseForbidden(
                'You do not have permission to access this page.'
            )

        return view_func(request, *args, **kwargs)

    return wrapper


# Home
def home(request):

    movies = Movie.objects.annotate(
        average_rating=Avg('reviews__score')
    ).order_by('-release_year')[:6]

    actors = Actor.objects.annotate(
        movie_count=Count('movies', distinct=True)
    )[:6]

    reviews = Review.objects.all().order_by('-created_at')[:5]

    context = {
        'movies': movies,
        'actors': actors,
        'reviews': reviews,
    }

    return render(request, 'main/home.html', context)


# Add Actor
@login_required
@permission_required('actors.add_actor', raise_exception=True)
def add_actor(request):

    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()

            messages.success(request, 'Actor added successfully!')

            return redirect('all_actors')

    else:
        form = ActorForm()

    return render(request, 'actors/add_actor.html', {
        'form': form
    })


# All Actors
def all_actors(request):

    actors = Actor.objects.annotate(
        movie_count=Count('movies', distinct=True)
    )

    search = request.GET.get('search')

    if search:
        actors = actors.filter(name__icontains=search)

    paginator = Paginator(actors, 6)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {
        'actors': page_obj,
        'page_obj': page_obj,
        'search': search,
    }

    return render(request, 'actors/all_actors.html', context)


# Actor Details
def actor_detail(request, actor_id):

    actor = get_object_or_404(Actor, id=actor_id)

    movies = actor.movies.annotate(
        average_rating=Avg('reviews__score')
    )

    context = {
        'actor': actor,
        'movies': movies,
    }

    return render(request, 'actors/actor_detail.html', context)


# Edit Actor
@login_required
@permission_required('actors.change_actor', raise_exception=True)
def edit_actor(request, actor_id):

    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES, instance=actor)

        if form.is_valid():
            form.save()

            messages.success(request, 'Actor updated successfully!')

            return redirect('actor_detail', actor_id=actor.id)

    else:
        form = ActorForm(instance=actor)

    return render(request, 'actors/edit_actor.html', {
        'form': form,
        'actor': actor,
    })


# Delete Actor
@login_required
@permission_required('actors.delete_actor', raise_exception=True)
def delete_actor(request, actor_id):

    actor = get_object_or_404(Actor, id=actor_id)

    if request.method == 'POST':
        actor.delete()

        messages.success(request, 'Actor deleted successfully!')

        return redirect('all_actors')

    return render(request, 'actors/delete_actor.html', {
        'actor': actor,
    })
