
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import Profile
from .forms import ProfileForm
from movies.models import Movie, Review


# Register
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

                # Validate Password
                validate_password(password)

                # Create User and Profile Together
                with transaction.atomic():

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

                messages.success(
                    request,
                    'Account created successfully!'
                )

                return redirect('home')

            except ValidationError as error:

                for message in error.messages:
                    messages.error(request, message)

    return render(request, 'accounts/register.html')


# Login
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

            messages.success(
                request,
                'Welcome back!'
            )

            return redirect('home')

        else:
            messages.error(
                request,
                'Invalid username or password.'
            )

    return render(request, 'accounts/login.html')


# Logout
def logout_view(request):

    logout(request)

    messages.success(
        request,
        'You have been logged out.'
    )

    return redirect('home')


# User Profile
def profile_view(request, username):

    if request.user.is_authenticated and request.user.username == username:
        profile_user = request.user

    else:
        profile_user = User.objects.filter(
            username=username
        ).first()

    if not profile_user:
        messages.error(request, 'User not found.')
        return redirect('home')

    profile = Profile.objects.filter(
        user=profile_user
    ).first()

    reviews = profile_user.reviews.select_related(
        'movie'
    ).order_by('-created_at')

    favorite_movies = (
        profile.favorite_movies.all()
        if profile else Movie.objects.none()
    )

    context = {
        'profile_user': profile_user,
        'profile': profile,
        'reviews': reviews,
        'favorite_movies': favorite_movies,
    }

    return render(
        request,
        'accounts/profile.html',
        context
    )


# Edit Profile
@login_required
def edit_profile(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():

            form.save()

            request.user.first_name = request.POST.get(
                'first_name', ''
            )

            request.user.last_name = request.POST.get(
                'last_name', ''
            )

            request.user.save()

            messages.success(
                request,
                'Profile updated successfully!'
            )

            return redirect(
                'profile',
                username=request.user.username
            )

    else:
        form = ProfileForm(instance=profile)

    context = {
        'form': form,
        'profile': profile,
    }

    return render(
        request,
        'accounts/edit_profile.html',
        context
    )


# Toggle Favorite Movie
@login_required
def toggle_favorite(request, movie_id):

    if request.method == 'POST':

        movie = get_object_or_404(
            Movie,
            id=movie_id
        )

        profile, created = Profile.objects.get_or_create(
            user=request.user
        )

        if profile.favorite_movies.filter(
            id=movie.id
        ).exists():

            profile.favorite_movies.remove(movie)

            messages.success(
                request,
                'Movie removed from favorites.'
            )

        else:

            profile.favorite_movies.add(movie)

            messages.success(
                request,
                'Movie added to favorites!'
            )

        return redirect(
            'movie_detail',
            movie_id=movie.id
        )

    return redirect('all_movies')


# Delete Review
@login_required
def delete_review(request, review_id):

    review = get_object_or_404(Review, id=review_id)

    # Check if user owns the review or has permission
    is_owner = review.user == request.user
    can_delete_all = request.user.has_perm('movies.delete_review')

    if not (is_owner or can_delete_all):
        return HttpResponseForbidden(
            'You do not have permission to delete this review.'
        )

    if request.method == 'POST':

        movie_id = review.movie.id

        review.delete()

        messages.success(
            request,
            'Review deleted successfully!'
        )

        return redirect('movie_detail', movie_id=movie_id)

    return redirect('movie_detail', movie_id=review.movie.id)
