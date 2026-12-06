from django.shortcuts import render, redirect, get_object_or_404
from .form import MovieForm, ReviewForm , MovieImageForm
from .models import Movie, Review, MovieImage


def all_movies(request):

    movies = Movie.objects.all()

    search = request.GET.get('search')

    if search:
        movies = movies.filter(title__icontains=search)

    category = request.GET.get('category')

    if category:
        movies = movies.filter(category=category)

    age_rating = request.GET.get('age_rating')

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    context = {
        'movies': movies,
        'categories': Movie.CATEGORY_CHOICES,
        'age_ratings': Movie.AGE_RATING_CHOICES,
        'search': search,
        'selected_category': category,
        'selected_age_rating': age_rating,
    }

    return render(request, 'movies/all_movies.html', context)

def add_movie(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('all_movies')

    else:
        form = MovieForm()

    return render(request, 'movies/add_movie.html', {
        'form': form
    })
    
def movie_detail(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.movie = movie
            review.save()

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
        return redirect('all_movies')

    return render(request, 'movies/delete_movie.html', {
        'movie': movie,
    })