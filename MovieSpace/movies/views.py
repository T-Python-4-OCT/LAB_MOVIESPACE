from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie
from .forms import MovieForm
from django.db.models import Count
from actors.models import Actor
from .models import Review

# Create your views here.
def manage_movies(request):
    movies = Movie.objects.all().order_by('-release_year')

    return render(request, 'movies/manage_movies.html', { 'movies': movies } )

def add_movie(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('manage_movies')
    else:
        form = MovieForm()

    return render(request, 'movies/movie_form.html', {
        'form': form,
        'page_title': 'Add New Movie'
    })


def edit_movie(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES, instance=movie)

        if form.is_valid():
            form.save()
            return redirect('manage_movies')
    else:
        form = MovieForm(instance=movie)

    return render(request, 'movies/movie_form.html', {
        'form': form,
        'page_title': 'Edit Movie'
    })


def delete_movie(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        movie.delete()
        return redirect('manage_movies')

    return render(request, 'movies/confirm_delete.html', {
        'movie': movie
    })


def home(request):
    recent_movies = Movie.objects.order_by('-id')[:8]

    top_actors = Actor.objects.annotate(
        movie_count=Count('movies')
    ).order_by('-movie_count', 'name')[:6]

    latest_reviews = Review.objects.select_related(
        'movie'
    ).order_by('-created_at')[:6]

    return render(request, 'home.html', {
        'recent_movies': recent_movies,
        'top_actors': top_actors,
        'latest_reviews': latest_reviews,
    })

def movie_detail(request, movie_id):
    movie = get_object_or_404(
        Movie.objects.prefetch_related(
            'cast',
            'reviews',
            'gallery_images'
        ),
        id=movie_id
    )

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
    })