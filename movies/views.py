from django.contrib import messages
from django.db.models import Avg
from django.shortcuts import render, redirect, get_object_or_404

from .forms import MovieForm, ReviewForm, MovieImageForm
from .models import Movie, MovieImage


def movie_list(request):
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    age_rating = request.GET.get('age_rating', '')

    movies = Movie.objects.all().order_by('-release_year')

    if query:
        movies = movies.filter(title__icontains=query)
    if category:
        movies = movies.filter(category=category)
    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    return render(request, 'movies/movie_list.html', {
        'movies': movies,
        'query': query,
        'category': category,
        'age_rating': age_rating,
        'categories': Movie.CATEGORY_CHOICES,
        'age_ratings': Movie.AGE_RATING_CHOICES,
    })


def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.save()
            messages.success(request, 'Thanks! Your review was posted.')
            return redirect('movies:movie_detail', movie_id=movie.id)
    else:
        review_form = ReviewForm()

    reviews = movie.reviews.all().order_by('-created_at')
    avg_score = reviews.aggregate(Avg('score'))['score__avg']

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'cast': movie.cast.all().order_by('name'),
        'images': movie.images.all(),
        'reviews': reviews,
        'avg_score': avg_score,
        'review_form': review_form,
    })


def movie_create(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f'"{movie.title}" was added.')
            return redirect('movies:movie_detail', movie_id=movie.id)
    else:
        form = MovieForm()

    return render(request, 'movies/movie_form.html', {
        'form': form,
        'title': 'Add Movie',
    })


def movie_update(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    old_image = movie.featured_image.name

    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            # A new image was uploaded: remove the old file from media/
            if 'featured_image' in form.changed_data:
                movie.featured_image.storage.delete(old_image)
            messages.success(request, f'"{movie.title}" was updated.')
            return redirect('movies:movie_detail', movie_id=movie.id)
    else:
        form = MovieForm(instance=movie)

    return render(request, 'movies/movie_form.html', {
        'form': form,
        'title': 'Edit Movie',
        'movie': movie,
        'images': movie.images.all(),
        'image_form': MovieImageForm(),
    })


def movie_delete(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        title = movie.title
        # Remove the image files first; the database rows are removed by CASCADE
        for movie_image in movie.images.all():
            movie_image.image.delete(save=False)
        movie.featured_image.delete(save=False)
        movie.delete()
        messages.success(request, f'"{title}" was deleted.')
        return redirect('movies:movie_list')

    return render(request, 'movies/movie_confirm_delete.html', {'movie': movie})


def gallery_add(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method != 'POST':
        return redirect('movies:movie_update', movie_id=movie.id)

    image_form = MovieImageForm(request.POST, request.FILES)
    if image_form.is_valid():
        movie_image = image_form.save(commit=False)
        movie_image.movie = movie
        movie_image.save()
        messages.success(request, 'Image added to the gallery.')
        return redirect('movies:movie_update', movie_id=movie.id)

    # Invalid upload: show the edit page again with the error
    return render(request, 'movies/movie_form.html', {
        'form': MovieForm(instance=movie),
        'title': 'Edit Movie',
        'movie': movie,
        'images': movie.images.all(),
        'image_form': image_form,
    })


def gallery_delete(request, image_id):
    movie_image = get_object_or_404(MovieImage, id=image_id)
    movie_id = movie_image.movie.id

    if request.method == 'POST':
        movie_image.image.delete(save=False)
        movie_image.delete()
        messages.success(request, 'Image removed from the gallery.')

    return redirect('movies:movie_update', movie_id=movie_id)
