
from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Avg, Count
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required, permission_required

from .form import MovieForm, ReviewForm, MovieImageForm
from .models import Movie, Review, MovieImage
from accounts.models import Profile


# Superuser Permission
def superuser_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return redirect('login')

        if not request.user.is_superuser:
            return HttpResponseForbidden(
                'You do not have permission to access this page.'
            )

        return view_func(request, *args, **kwargs)

    return wrapper


# All Movies
def all_movies(request):

    movies = Movie.objects.annotate(
        average_rating=Avg('reviews__score'),
        review_count=Count('reviews', distinct=True)
    )

    search = request.GET.get('search')

    if search:
        movies = movies.filter(title__icontains=search)

    categories = request.GET.getlist('category')

    if categories:
        movies = movies.filter(category__in=categories)

    age_rating = request.GET.get('age_rating')

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    paginator = Paginator(movies, 6)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {
        'movies': page_obj,
        'page_obj': page_obj,
        'categories': Movie.CATEGORY_CHOICES,
        'age_ratings': Movie.AGE_RATING_CHOICES,
        'search': search,
        'selected_categories': categories,
        'selected_age_rating': age_rating,
    }

    return render(request, 'movies/all_movies.html', context)


# Add Movie
@login_required
@permission_required('movies.add_movie', raise_exception=True)
def add_movie(request):

    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, 'Movie added successfully!')
            return redirect('all_movies')

    else:
        form = MovieForm()

    return render(request, 'movies/add_movie.html', {
        'form': form
    })


# Movie Details and Reviews
def movie_detail(request, movie_id):

    movie = get_object_or_404(
        Movie.objects.annotate(
            average_rating=Avg('reviews__score'),
            review_count=Count('reviews', distinct=True)
        ),
        id=movie_id
    )

    if request.method == 'POST':

        # Only authenticated users can write reviews
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to write a review.')
            return redirect('login')

        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()

            messages.success(
                request,
                'Your review was submitted successfully!'
            )

            return redirect('movie_detail', movie_id=movie.id)

    else:
        form = ReviewForm()

    reviews = movie.reviews.all().order_by('-created_at')

    # Check Favorite Status
    is_favorite = False

    if request.user.is_authenticated:
        profile = Profile.objects.filter(user=request.user).first()

        if profile:
            is_favorite = profile.favorite_movies.filter(
                id=movie.id
            ).exists()

    context = {
        'movie': movie,
        'form': form,
        'reviews': reviews,
        'is_favorite': is_favorite,
    }

    return render(request, 'movies/movie_detail.html', context)


# Add Movie Image
@superuser_required
def add_movie_image(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        form = MovieImageForm(request.POST, request.FILES)

        if form.is_valid():
            image = form.save(commit=False)
            image.movie = movie
            image.save()

            messages.success(request, 'Image added successfully!')

            return redirect('movie_detail', movie_id=movie.id)

    else:
        form = MovieImageForm()

    return render(request, 'movies/add_movie_image.html', {
        'form': form,
        'movie': movie,
    })


# Delete Movie Image
@superuser_required
def delete_movie_image(request, movie_id, image_id):

    movie = get_object_or_404(Movie, id=movie_id)

    image = get_object_or_404(
        MovieImage,
        id=image_id,
        movie=movie
    )

    if request.method == 'POST':
        image.delete()

        messages.success(request, 'Image deleted successfully!')

        return redirect('movie_detail', movie_id=movie.id)

    return render(request, 'movies/delete_movie_image.html', {
        'movie': movie,
        'image': image,
    })


# Edit Movie
@login_required
@permission_required('movies.change_movie', raise_exception=True)
def edit_movie(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES, instance=movie)

        if form.is_valid():
            form.save()

            messages.success(request, 'Movie updated successfully!')

            return redirect('movie_detail', movie_id=movie.id)

    else:
        form = MovieForm(instance=movie)

    return render(request, 'movies/edit_movie.html', {
        'form': form,
        'movie': movie,
    })


# Delete Movie
# Delete Movie
@login_required
@permission_required('movies.delete_movie', raise_exception=True)
def delete_movie(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        movie.delete()

        messages.success(request, 'Movie deleted successfully!')

        return redirect('all_movies')

    return render(request, 'movies/delete_movie.html', {
        'movie': movie,
    })