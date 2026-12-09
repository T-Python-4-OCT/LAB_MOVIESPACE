
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from .models import Profile
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


def register_view(request):

    if request.method == 'POST':

        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        bio = request.POST.get('bio')
        profile_picture = request.FILES.get('profile_picture')
        twitter_link = request.POST.get('twitter_link')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')

        else:
            try:
                validate_password(password)

                user = User.objects.create_user(
                    first_name=first_name,
                    last_name=last_name,
                    username=username,
                    password=password
                )

                Profile.objects.create(
                    user=user,
                    bio=bio,
                    profile_picture=profile_picture,
                    twitter_link=twitter_link
                )

                login(request, user)

                messages.success(request, 'Account created successfully!')

                return redirect('home')

            except ValidationError as error:
                for message in error.messages:
                    messages.error(request, message)

    return render(request, 'accounts/register.html')


def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(request, 'Welcome back!')

            return redirect('home')

        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/login.html')


def logout_view(request):

    logout(request)

    messages.success(request, 'You have been logged out.')

    return redirect('home')


def profile_view(request, username):

    profile_user = User.objects.filter(username=username).first()

    if not profile_user:
        messages.error(request, 'User not found.')
        return redirect('home')

    profile = Profile.objects.filter(user=profile_user).first()

    reviews = profile_user.reviews.select_related(
        'movie'
    ).order_by('-created_at')

    context = {
        'profile_user': profile_user,
        'profile': profile,
        'reviews': reviews,
    }

    return render(request, 'accounts/profile.html', context)
