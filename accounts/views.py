from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import render, redirect
from django.utils.http import url_has_allowed_host_and_scheme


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
