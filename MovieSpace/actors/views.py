from django.shortcuts import render, redirect, get_object_or_404
from .models import Actor
from .forms import ActorForm


def actor_list(request):
    q = request.GET.get('q', '').strip()
    actors = Actor.objects.all().order_by('name')
    if q:
        actors = actors.filter(name__icontains=q)
    return render(request, 'actors/actor_list.html', {'actors': actors, 'q': q})


def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    return render(request, 'actors/actor_detail.html', {'actor': actor})


def actor_add(request):
    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            return redirect('actors:detail', actor_id=actor.id)
    else:
        form = ActorForm()
    return render(request, 'actors/actor_form.html', {
        'form': form,
        'page_title': 'Add Actor',
        'submit_label': 'Add Actor',
    })


def actor_edit(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            return redirect('actors:detail', actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)
    return render(request, 'actors/actor_form.html', {
        'form': form,
        'actor': actor,
        'page_title': 'Edit Actor',
        'submit_label': 'Save Changes',
    })


def actor_delete(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    if request.method == 'POST':
        actor.delete()
        return redirect('actors:list')
    return render(request, 'actors/actor_confirm_delete.html', {'actor': actor})