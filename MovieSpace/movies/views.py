from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Avg
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Movie, MovieImage
from .forms import MovieForm, ReviewForm, GalleryForm


def list_view(request):
    q = request.GET.get('q', '')
    selected_categories = request.GET.getlist('category')
    age = request.GET.get('age', '')

    movies = Movie.objects.annotate(
        rating=Avg('reviews__score')
    ).order_by('-release_year', 'title', 'pk')

    if q:
        movies = movies.filter(title__icontains=q)

    if selected_categories:
        movies = movies.filter(category__in=selected_categories)

    if age:
        movies = movies.filter(age_rating=age)

    paginator = Paginator(movies, 5)

    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'movies/list.html', {
        'movies': page_obj,
        'page_obj': page_obj,
        'q': q,
        'selected_categories': selected_categories,
        'age': age,
        'categories': Movie.CATEGORIES,
        'ages': Movie.AGE_RATINGS,
    })


def detail_view(request, pk):
    movie = get_object_or_404(
        Movie.objects.annotate(
            rating=Avg('reviews__score')
        ),
        pk=pk
    )

    form = ReviewForm(
        request.POST if request.method == 'POST' else None
    )

    if request.method == 'POST' and form.is_valid():
        review = form.save(commit=False)
        review.movie = movie
        review.save()

        messages.success(request, 'Review added successfully.')

        return redirect('movies:detail', pk=pk)

    return render(request, 'movies/detail.html', {
        'movie': movie,
        'form': form,
        'reviews': movie.reviews.order_by('-created_at'),
        'rating': movie.rating
    })


def add_view(request):
    form = MovieForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None
    )

    if request.method == 'POST' and form.is_valid():
        movie = form.save()

        messages.success(request, 'Movie added successfully.')

        return redirect('movies:detail', pk=movie.pk)

    return render(request, 'movies/form.html', {
        'form': form,
        'heading': 'Add Movie'
    })


def edit_view(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    form = MovieForm(instance=movie)

    gallery_form = GalleryForm()

    if request.method == 'POST':

        if request.POST.get('action') == 'gallery':

            gallery_form = GalleryForm(
                request.POST,
                request.FILES
            )

            if gallery_form.is_valid():
                image = gallery_form.save(commit=False)
                image.movie = movie
                image.save()

                messages.success(
                    request,
                    'Gallery image added successfully.'
                )

                return redirect('movies:edit', pk=pk)

        else:

            form = MovieForm(
                request.POST,
                request.FILES,
                instance=movie
            )

            if form.is_valid():
                form.save()

                messages.success(
                    request,
                    'Movie updated successfully.'
                )

                return redirect('movies:detail', pk=pk)

    return render(request, 'movies/form.html', {
        'form': form,
        'heading': 'Edit Movie',
        'movie': movie,
        'gallery_form': gallery_form
    })


@require_POST
def remove_image_view(request, pk, image_pk):
    image = get_object_or_404(
        MovieImage,
        pk=image_pk,
        movie_id=pk
    )

    image.delete()

    messages.success(
        request,
        'Gallery image deleted successfully.'
    )

    return redirect('movies:edit', pk=pk)


def delete_view(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    if request.method == 'POST':
        movie.delete()

        messages.success(request, 'Movie deleted successfully.')

        return redirect('movies:list')

    return render(request, 'confirm.html', {
        'item': movie.title,
        'cancel': 'movies:detail',
        'pk': pk
    })