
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

def sign_up(request: HttpRequest):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()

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
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('home')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/signin.html', {})


def log_out(request: HttpRequest):
    auth_logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')