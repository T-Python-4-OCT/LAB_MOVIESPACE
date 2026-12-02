from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie
from .forms import MovieForm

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
