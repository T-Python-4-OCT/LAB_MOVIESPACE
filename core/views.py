from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_POST
from django.db.models import Avg, Count
from django.shortcuts import redirect, render
from django.views.decorators.http import require_safe
from movies.models import Movie, Review
from actors.models import Actor
from .forms import RegistrationForm


@require_safe
def home(request):
    movies = Movie.objects.annotate(average_score=Avg('reviews__score')).order_by('-release_year', 'title')[:4]
    actors = Actor.objects.annotate(movie_count=Count('movies')).order_by('-movie_count', 'name')[:4]
    collection = Movie.objects.prefetch_related('images')
    hero = collection.filter(title="Harry Potter and the Philosopher's Stone").first() or collection.first()
    remaining = collection.exclude(pk=hero.pk) if hero else collection.none()
    secondary = remaining.filter(title='Interstellar').first() or remaining.first()
    return render(
        request,
        'core/home.html',
        {
            'movies': movies,
            'actors': actors,
            'reviews': Review.objects.select_related('movie', 'author')[:3],
            'hero': hero,
            'secondary': secondary,
            'movie_count': Movie.objects.count(),
        },
    )


def _safe_next(request):
    target = request.POST.get('next', request.GET.get('next', ''))
    if target.startswith('/') and url_has_allowed_host_and_scheme(
        target, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return target
    return ''


@sensitive_post_parameters()
@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
def register(request):
    target = _safe_next(request)
    if request.user.is_authenticated:
        return redirect(target or 'core:home')
    form = RegistrationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Account created. Sign in to continue.')
        return redirect(reverse('core:login', query={'next': target} if target else None))
    return render(request, 'core/account.html', {'form': form, 'registering': True, 'next': target})


@sensitive_post_parameters()
@never_cache
@require_http_methods(['GET', 'HEAD', 'POST'])
def sign_in(request):
    target = _safe_next(request)
    if request.user.is_authenticated:
        return redirect(target or 'core:home')
    form = AuthenticationForm(request, data=request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect(target or 'core:home')
    return render(request, 'core/account.html', {'form': form, 'next': target})


@require_POST
def sign_out(request):
    logout(request)
    messages.success(request, 'You have signed out.')
    return redirect('core:home')
