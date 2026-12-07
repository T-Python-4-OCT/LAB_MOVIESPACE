
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Avg, Count
from django.contrib import messages

from .form import MovieForm, ReviewForm, MovieImageForm
from .models import Movie, Review, MovieImage


def all_movies(request):

    movies = Movie.objects.annotate(
        average_rating=Avg('reviews__score'),
        review_count=Count('reviews', distinct=True)
    )

    # Search
    search = request.GET.get('search')

    if search:
        movies = movies.filter(title__icontains=search)

    # Multiple Category Filters
    categories = request.GET.getlist('category')

    if categories:
        movies = movies.filter(category__in=categories)

    # Age Rating Filter
    age_rating = request.GET.get('age_rating')

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    # Pagination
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


def movie_detail(request, movie_id):

    movie = get_object_or_404(
        Movie.objects.annotate(
            average_rating=Avg('reviews__score'),
            review_count=Count('reviews', distinct=True)
        ),
        id=movie_id
    )

    if request.method == 'POST':
        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.movie = movie
            review.save()

            messages.success(request, 'Your review was submitted successfully!')

            return redirect('movie_detail', movie_id=movie.id)

    else:
        form = ReviewForm()

    reviews = movie.reviews.all().order_by('-created_at')

    context = {
        'movie': movie,
        'form': form,
        'reviews': reviews,
    }

    return render(request, 'movies/movie_detail.html', context)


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


def delete_movie(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        movie.delete()

        messages.success(request, 'Movie deleted successfully!')

        return redirect('all_movies')

    return render(request, 'movies/delete_movie.html', {
        'movie': movie,
    })
