from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.db.models import Avg
from django.shortcuts import get_object_or_404, render, redirect
from django.utils.http import url_has_allowed_host_and_scheme

from movies.models import Movie

from .forms import ProfileForm
from .models import Profile

User = get_user_model()


def get_next_url(request):
    """The page to return to after signing up or logging in (only pages on this site)."""
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return None


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('main:home')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Every new user gets an empty profile right away
            Profile.objects.create(user=user)
            login(request, user)
            messages.success(request, f'Welcome to MovieSpace, {user.username}!')
            return redirect(get_next_url(request) or 'main:home')
        messages.error(request, 'Your account was not created. Please fix the fields marked below.')
    else:
        form = UserCreationForm()

    return render(request, 'accounts/signup.html', {
        'form': form,
        'next': get_next_url(request) or '',
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect('main:home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}.')
            return redirect(get_next_url(request) or 'main:home')
        messages.error(request, 'Wrong username or password. Please try again.')
    else:
        form = AuthenticationForm(request)

    return render(request, 'accounts/login.html', {
        'form': form,
        'next': get_next_url(request) or '',
    })


def logout_view(request):
    # Logging out changes data (the session), so it only happens with POST
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have logged out.')
    return redirect('main:home')


def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    # get_or_create: users made before profiles existed (e.g. by createsuperuser) get one now
    profile, _ = Profile.objects.get_or_create(user=profile_user)
    reviews = profile_user.reviews.select_related('movie').order_by('-created_at')

    # The favorite movie is shown as a movie card, which needs its average rating
    favorite = None
    if profile.favorite_movie_id:
        favorite = Movie.objects.annotate(avg_score=Avg('reviews__score')).get(pk=profile.favorite_movie_id)

    return render(request, 'accounts/profile.html', {
        'profile_user': profile_user,
        'profile': profile,
        'reviews': reviews,
        'favorite': favorite,
        'is_owner': request.user == profile_user,
    })


@login_required
def profile_edit(request):
    # No username in the URL: you can only ever edit your own profile
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        # request.FILES carries the uploaded picture
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile was updated.')
            return redirect('accounts:profile', username=request.user.username)
        messages.error(request, 'Your profile was not saved. Please fix the fields marked below.')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'accounts/profile_edit.html', {'form': form})
