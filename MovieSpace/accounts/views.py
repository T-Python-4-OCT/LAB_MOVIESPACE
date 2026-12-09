
from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib.auth import (
    authenticate,
    login,
    logout as auth_logout
)
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import transaction
from django.contrib.auth.decorators import login_required

from .models import Profile
from .forms import UserUpdateForm, ProfileUpdateForm


def sign_up(request: HttpRequest):

    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():

            with transaction.atomic():
                user = form.save()
                Profile.objects.create(user=user)

            messages.success(
                request,
                f'Welcome {user.username}! Your account has been created successfully.'
            )

            return redirect('accounts:sign_in')

        messages.error(
            request,
            'Please correct the errors in the form.'
        )

    else:
        form = UserCreationForm()

    return render(request, 'accounts/signup.html', {
        'form': form
    })


def sign_in(request: HttpRequest):

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            messages.success(
                request,
                f'Welcome back, {user.username}!'
            )

            return redirect('home')

        messages.error(
            request,
            'Invalid username or password.'
        )

    return render(request, 'accounts/signin.html', {})


@require_POST
def log_out(request: HttpRequest):
    auth_logout(request)

    messages.success(
        request,
        'You have been logged out successfully.'
    )

    return redirect('home')


@login_required
def my_profile(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    return render(request, 'accounts/profile.html', {
        'profile': profile
    })


@login_required
def update_profile(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        user_form = UserUpdateForm(
            request.POST,
            instance=request.user
        )

        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if user_form.is_valid() and profile_form.is_valid():

            with transaction.atomic():
                user_form.save()
                profile_form.save()

            messages.success(
                request,
                'Your profile has been updated successfully!'
            )

            return redirect('accounts:my_profile')

        messages.error(
            request,
            'Please correct the errors in the form.'
        )

    else:
        user_form = UserUpdateForm(
            instance=request.user
        )

        profile_form = ProfileUpdateForm(
            instance=profile
        )

    return render(request, 'accounts/update_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile,
    })
