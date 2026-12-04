from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie, MovieImage
from .forms import MovieForm, ReviewForm, MovieImageForm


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
            return redirect('movies:movie_detail', movie_id=movie.id)
    else:
        review_form = ReviewForm()

    cast = movie.cast.all().order_by('name')
    reviews = movie.reviews.all().order_by('-created_at')
    images = movie.images.all()

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'cast': cast,
        'reviews': reviews,
        'images': images,
        'review_form': review_form,
    })


def movie_create(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            return redirect('movies:movie_detail', movie_id=movie.id)
    else:
        form = MovieForm()

    return render(request, 'movies/movie_form.html', {
        'form': form,
        'title': 'Add Movie',
    })


def movie_update(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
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
        movie.delete()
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

    return redirect('movies:movie_update', movie_id=movie_id)
