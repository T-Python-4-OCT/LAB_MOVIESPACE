from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie
from .forms import MovieForm, ReviewForm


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

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'cast': cast,
        'reviews': reviews,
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
    })


def movie_delete(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        movie.delete()
        return redirect('movies:movie_list')

    return render(request, 'movies/movie_confirm_delete.html', {'movie': movie})
