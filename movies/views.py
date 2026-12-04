from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie
from .forms import MovieForm


def movie_list(request):
    movies = Movie.objects.all().order_by('-release_year')

    return render(request, 'movies/movie_list.html', {'movies': movies})


def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    cast = movie.cast.all().order_by('name')

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'cast': cast,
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
