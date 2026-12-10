from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Avg

from .forms import (
    RegisterForm,
    LoginForm,
    UserProfileForm,
    ProfileForm,
    RegisterProfileForm
)

from .models import Profile


@never_cache
def register_view(request):
    if request.user.is_authenticated:
        return redirect('main:home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        profile_form = RegisterProfileForm(
            request.POST,
            request.FILES
        )

        user_valid = form.is_valid()
        profile_valid = profile_form.is_valid()

        if user_valid and profile_valid:
            with transaction.atomic():
                user = form.save()
                profile = profile_form.save(commit=False)
                profile.user = user
                profile.save()

            login(request, user)

            messages.success(
                request,
                'Your account has been created successfully.'
            )

            return redirect('main:home')

    else:
        form = RegisterForm()
        profile_form = RegisterProfileForm()

    return render(request, 'accounts/register.html', {
        'form': form,
        'profile_form': profile_form
    })


@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect('main:home')

    next_url = request.POST.get('next') or request.GET.get('next')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                'You have signed in successfully.'
            )

            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure()
            ):
                return redirect(next_url)

            return redirect('main:home')

    else:
        form = LoginForm(request)

    return render(request, 'accounts/login.html', {
        'form': form,
        'next': next_url or ''
    })


@never_cache
@login_required
@require_POST
def logout_view(request):
    logout(request)

    messages.success(
        request,
        'You have signed out successfully.'
    )

    return redirect('main:home')


@never_cache
@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    reviews = request.user.reviews.select_related(
        'movie',
        'user'
    ).order_by('-created_at')

    page = Paginator(reviews, 9).get_page(
        request.GET.get('page')
    )

    favorites = request.user.favorite_movies.annotate(
        rating=Avg('reviews__score')
    ).order_by('title', 'pk')

    favorite_page = Paginator(favorites, 6).get_page(
        request.GET.get('favorites_page')
    )

    account_types = []

    if request.user.is_superuser:
        account_types.append('Admin')

    else:
        if request.user.groups.filter(name='Editors').exists():
            account_types.append('Editor')

        if request.user.groups.filter(name='Moderators').exists():
            account_types.append('Moderator')

    account_type = ' / '.join(account_types) or 'Member'

    return render(request, 'accounts/profile.html', {
        'profile': profile,
        'favorites': favorite_page,
        'favorite_count': favorites.count(),
        'reviews': page,
        'review_count': reviews.count(),
        'average_score': reviews.aggregate(
            value=Avg('score')
        )['value'],
        'account_type': account_type
    })


@never_cache
@login_required
def edit_profile_view(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    data = request.POST if request.method == 'POST' else None
    files = request.FILES if request.method == 'POST' else None

    user_form = UserProfileForm(
        data,
        instance=request.user
    )

    profile_form = ProfileForm(
        data,
        files,
        instance=profile
    )

    if request.method == 'POST':
        user_valid = user_form.is_valid()
        profile_valid = profile_form.is_valid()

        if user_valid and profile_valid:
            with transaction.atomic():
                user_form.save()
                profile_form.save()

            messages.success(
                request,
                'Your profile has been updated.'
            )

            return redirect('accounts:profile')

    return render(request, 'accounts/profile_edit.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile
    })