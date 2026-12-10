from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Avg
from django.core.paginator import Paginator
from django.views.decorators.cache import never_cache

from .models import Actor
from .forms import ActorForm


@never_cache
def list_view(request):
    q = request.GET.get('q', '')

    actors = Actor.objects.filter(
        name__icontains=q
    ).order_by('name', 'pk')

    paginator = Paginator(actors, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'actors/list.html', {
        'actors': page_obj,
        'page_obj': page_obj,
        'q': q
    })


@never_cache
def detail_view(request, pk):
    actor = get_object_or_404(Actor, pk=pk)

    movies = actor.movies.annotate(
        rating=Avg('reviews__score')
    )

    return render(request, 'actors/detail.html', {
        'actor': actor,
        'movies': movies
    })


@never_cache
@login_required
def add_view(request):
    if not request.user.has_perm('actors.add_actor'):
        raise PermissionDenied

    form = ActorForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None
    )

    if request.method == 'POST' and form.is_valid():
        actor = form.save()

        messages.success(
            request,
            'Actor added successfully.'
        )

        return redirect('actors:detail', pk=actor.pk)

    return render(request, 'actors/form.html', {
        'form': form,
        'heading': 'Add Actor'
    })


@never_cache
@login_required
def edit_view(request, pk):
    if not request.user.has_perm('actors.change_actor'):
        raise PermissionDenied

    actor = get_object_or_404(Actor, pk=pk)

    form = ActorForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
        instance=actor
    )

    if request.method == 'POST' and form.is_valid():
        form.save()

        messages.success(
            request,
            'Actor updated successfully.'
        )

        return redirect('actors:detail', pk=actor.pk)

    return render(request, 'actors/form.html', {
        'form': form,
        'heading': 'Edit Actor',
        'actor': actor
    })


@never_cache
@login_required
def delete_view(request, pk):
    if not request.user.has_perm('actors.delete_actor'):
        raise PermissionDenied

    actor = get_object_or_404(Actor, pk=pk)

    if request.method == 'POST':
        actor.delete()

        messages.success(
            request,
            'Actor deleted successfully.'
        )

        return redirect('actors:list')

    return render(request, 'confirm.html', {
        'item': actor.name,
        'cancel': 'actors:detail',
        'pk': pk
    })
