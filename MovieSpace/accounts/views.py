from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db import transaction, IntegrityError
from .models import Account, Bookmark
from django.contrib.auth.decorators import login_required
from movies.models import Review, Movie


def signup(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not first_name or not last_name or not username or not password:
            messages.error(request, 'All fields are required.')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')

        else:
            try:
                with transaction.atomic():
                   user = User.objects.create_user(
                    username=username,
                    password=password
                    )

                Account.objects.create(
                    user=user,
                    first_name=first_name,
                    last_name=last_name
                    )

                messages.success(request, 'Account created successfully!')
                return redirect('accounts:signin')
            except IntegrityError:
              messages.error(request, 'Failed to create account.')


    return render(request, 'accounts/signup.html')


def signin(request):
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
            messages.success(request, 'Signed in successfully!')
            return redirect('main:home')

        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/signin.html')


def signout(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Signed out successfully!')

    return redirect('main:home')

@login_required(login_url='accounts:signin')
def profile(request):
    account, created = Account.objects.get_or_create(user=request.user)

    bookmarks = Bookmark.objects.filter(user=request.user)

    return render(request, 'accounts/profile.html', {
        'account': account,
        'bookmarks': bookmarks
    })
@login_required(login_url='accounts:signin')
def update_profile(request):
    account, created = Account.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        try:
            with transaction.atomic():
                account.first_name = request.POST.get('first_name')
                account.last_name = request.POST.get('last_name')
                account.about = request.POST.get('about')
                account.twitter_link = request.POST.get('twitter_link')

                if request.FILES.get('avatar'):
                    account.avatar = request.FILES.get('avatar')

                account.save()

            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
        except IntegrityError:
            messages.error(request, 'Failed to update profile.')

        return render(request, 'accounts/update_profile.html', {
            'account': account
        })

def public_profile(request, user_id):
    profile_user = get_object_or_404(User, id=user_id)

    account = Account.objects.filter(user=profile_user).first()

    reviews = Review.objects.filter(
        user=profile_user
    ).order_by('-created_at')

    return render(request, 'accounts/public_profile.html', {
        'account': account,
        'profile_user': profile_user,
        'reviews': reviews
    })
@login_required(login_url='accounts:signin')
def add_bookmark(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        bookmark, created = Bookmark.objects.get_or_create(
            user=request.user,
            movie=movie
        )

        if created:
            messages.success(request, 'Movie bookmarked successfully!')
        else:
            bookmark.delete()
            messages.success(request, 'Bookmark removed successfully!')

    return redirect('movies:movie_detail', movie_id=movie.id)