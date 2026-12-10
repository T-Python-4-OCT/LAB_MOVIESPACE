from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from .forms import RegisterForm
from .models import Profile


# Login
def login_view(request):

    if request.user.is_authenticated:
        return redirect('home')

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

            messages.success(
                request,
                f'Welcome back, {user.username}!'
            )

            return redirect('home')

        else:

            messages.error(
                request,
                'Invalid username or password.'
            )

    return render(request, 'accounts/login.html')


# Logout
@require_POST
def logout_view(request):

    logout(request)

    messages.success(
        request,
        'You have been logged out successfully!'
    )

    return redirect('home')


# Register
def register_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            try:

                with transaction.atomic():

                    user = form.save()

                    Profile.objects.get_or_create(user=user)

                messages.success(
                    request,
                    f'Account created successfully, {user.username}!'
                )

                return redirect('login')

            except Exception:

                messages.error(
                    request,
                    'Something went wrong while creating your account.'
                )

        else:

            messages.error(
                request,
                'Please check your registration information.'
            )

    else:

        form = RegisterForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })


# Profile
@login_required(login_url='login')
def profile_view(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    reviews = request.user.reviews.all().order_by('-created_at')

    context = {
        'profile': profile,
        'reviews': reviews
    }

    return render(request, 'accounts/profile.html', context)


# Edit Profile
def edit_profile_view(request):

    if not request.user.is_authenticated:

        messages.warning(
            request,
            'Only registered users can update their profile.'
        )

        return redirect('login')

    if request.method == 'POST':

        try:

            with transaction.atomic():

                # Get Current User
                user = request.user

                # Update User Information
                user.first_name = request.POST.get('first_name')
                user.last_name = request.POST.get('last_name')
                user.email = request.POST.get('email')

                user.save()

                # Get User Profile
                profile, created = Profile.objects.get_or_create(
                    user=user
                )

                # Update Profile Information
                profile.bio = request.POST.get('bio')
                profile.city = request.POST.get('city')

                profile.birth_date = request.POST.get('birth_date') or None

                # Update Profile Picture
                profile.avatar = request.FILES.get(
                    'avatar',
                    profile.avatar
                )

                profile.save()

            messages.success(
                request,
                'Your profile was updated successfully!'
            )

            return redirect('profile')

        except Exception:

            messages.error(
                request,
                'Something went wrong while updating your profile.'
            )

            return redirect('edit_profile')

    # Get Profile Information
    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    return render(
        request,
        'accounts/edit_profile.html',
        {
            'profile': profile
        }
    )


# View Another User Profile
def user_profile_view(request, user_id):

    profile_user = User.objects.filter(id=user_id).first()

    if profile_user is None:

        messages.error(request, 'User not found.')

        return redirect('all_movies')

    profile, created = Profile.objects.get_or_create(
        user=profile_user
    )

    reviews = profile_user.reviews.all().order_by('-created_at')

    return render(request, 'accounts/user_profile.html', {
        'profile_user': profile_user,
        'profile': profile,
        'reviews': reviews
    })