from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .models import Actor
from .forms import ActorForm


def check_permission(request, perm, action):
    if not request.user.is_authenticated:
        messages.error(request, "Please sign in to continue.")
        return redirect(f"{reverse('accounts:sign_in')}?next={request.path}")
    if not request.user.has_perm(perm):
        messages.error(request, f"You don't have permission to {action}.")
        return redirect("actors:list")
    return None


def actor_list(request):
    q = request.GET.get('q', '').strip()
    actors = Actor.objects.all().order_by('name', 'id')
    if q:
        actors = actors.filter(name__icontains=q)

    paginator = Paginator(actors, 5)
    page_obj = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)
    query = params.urlencode()

    return render(request, 'actors/actor_list.html', {
        'page_obj': page_obj,
        'query': query,
        'q': q,
    })


def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    return render(request, 'actors/actor_detail.html', {'actor': actor})


def actor_add(request):
    denied = check_permission(request, "actors.add_actor", "add actors")
    if denied:
        return denied

    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            actor = form.save()
            messages.success(request, f'Actor "{actor.name}" was added successfully.')
            return redirect('actors:detail', actor_id=actor.id)
        messages.error(request, 'Please fix the errors below.')
    else:
        form = ActorForm()
    return render(request, 'actors/actor_form.html', {
        'form': form,
        'page_title': 'Add Actor',
        'submit_label': 'Add Actor',
    })


def actor_edit(request, actor_id):
    denied = check_permission(request, "actors.change_actor", "edit actors")
    if denied:
        return denied

    actor = get_object_or_404(Actor, id=actor_id)
    if request.method == 'POST':
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            messages.success(request, f'Actor "{actor.name}" was updated successfully.')
            return redirect('actors:detail', actor_id=actor.id)
        messages.error(request, 'Please fix the errors below.')
    else:
        form = ActorForm(instance=actor)
    return render(request, 'actors/actor_form.html', {
        'form': form,
        'actor': actor,
        'page_title': 'Edit Actor',
        'submit_label': 'Save Changes',
    })


def actor_delete(request, actor_id):
    denied = check_permission(request, "actors.delete_actor", "delete actors")
    if denied:
        return denied

    actor = get_object_or_404(Actor, id=actor_id)
    if request.method == 'POST':
        name = actor.name
        actor.delete()
        messages.success(request, f'Actor "{name}" was deleted.')
        return redirect('actors:list')
    return render(request, 'actors/actor_confirm_delete.html', {'actor': actor})