from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache

from .forms import RegisterForm, LoginForm


@never_cache
def register_view(request):
    if request.user.is_authenticated:
        return redirect('main:home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                'Your account has been created successfully.'
            )

            return redirect('main:home')

    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {
        'form': form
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