from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Avg
from .models import Actor
from .forms import ActorForm

def list_view(request):
    q = request.GET.get('q', '')
    actors = Actor.objects.filter(name__icontains=q).order_by('name')
    return render(request, 'actors/list.html', {'actors': actors, 'q': q})

def detail_view(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    return render(request, 'actors/detail.html', {'actor': actor, 'movies': actor.movies.annotate(rating=Avg('reviews__score'))})

def add_view(request):
    form = ActorForm(request.POST if request.method == 'POST' else None, request.FILES if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        actor = form.save()
        return redirect('actors:detail', pk=actor.pk)
    return render(request, 'actors/form.html', {'form': form, 'heading': 'Add Actor'})

def edit_view(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    form = ActorForm(request.POST if request.method == 'POST' else None, request.FILES if request.method == 'POST' else None, instance=actor)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('actors:detail', pk=pk)
    return render(request, 'actors/form.html', {'form': form, 'heading': 'Edit Actor', 'actor': actor})

def delete_view(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    if request.method == 'POST':
        actor.delete()
        return redirect('actors:list')
    return render(request, 'confirm.html', {'item': actor.name, 'cancel': 'actors:detail', 'pk': pk})
