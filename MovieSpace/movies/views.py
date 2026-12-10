from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Avg
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache

from .models import Movie, MovieImage, Review
from .forms import MovieForm, ReviewForm, GalleryForm


@never_cache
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
        movies = movies.filter(
            category__in=selected_categories
        )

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


@never_cache
def detail_view(request, pk):
    movie = get_object_or_404(
        Movie.objects.annotate(
            rating=Avg('reviews__score')
        ),
        pk=pk
    )

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.warning(
                request,
                'Please sign in to write a review.'
            )

            return redirect_to_login(
                request.get_full_path()
            )

    form = ReviewForm(
        request.POST if request.method == 'POST' else None
    )

    if request.method == 'POST' and form.is_valid():
        review = form.save(commit=False)
        review.movie = movie
        review.user = request.user
        review.save()

        messages.success(
            request,
            'Review added successfully.'
        )

        return redirect('movies:detail', pk=pk)

    reviews = movie.reviews.select_related(
        'user'
    ).order_by('-created_at')

    return render(request, 'movies/detail.html', {
        'movie': movie,
        'form': form,
        'reviews': reviews,
        'rating': movie.rating
    })


@never_cache
@login_required
def add_view(request):
    if not request.user.has_perm('movies.add_movie'):
        raise PermissionDenied

    form = MovieForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None
    )

    if request.method == 'POST' and form.is_valid():
        movie = form.save()

        messages.success(
            request,
            'Movie added successfully.'
        )

        return redirect('movies:detail', pk=movie.pk)

    return render(request, 'movies/form.html', {
        'form': form,
        'heading': 'Add Movie'
    })


@never_cache
@login_required
def edit_view(request, pk):
    if not request.user.has_perm('movies.change_movie'):
        raise PermissionDenied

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


@login_required
@require_POST
def remove_image_view(request, pk, image_pk):
    if not request.user.has_perm('movies.change_movie'):
        raise PermissionDenied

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


@never_cache
@login_required
def delete_view(request, pk):
    if not request.user.has_perm('movies.delete_movie'):
        raise PermissionDenied

    movie = get_object_or_404(Movie, pk=pk)

    if request.method == 'POST':
        movie.delete()

        messages.success(
            request,
            'Movie deleted successfully.'
        )

        return redirect('movies:list')

    return render(request, 'confirm.html', {
        'item': movie.title,
        'cancel': 'movies:detail',
        'pk': pk
    })


@login_required
@require_POST
def favorite_view(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    if request.POST.get('action') == 'remove':
        movie.liked_by.remove(request.user)

        messages.info(
            request,
            'Movie removed from your favorites.'
        )

    else:
        movie.liked_by.add(request.user)

        messages.success(
            request,
            'Movie added to your favorites.'
        )

    next_url = request.POST.get('next')

    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):
        return redirect(next_url)

    return redirect('movies:detail', pk=pk)

@login_required
@require_POST
def delete_review_view(request, pk, review_pk):
    if not request.user.has_perm('movies.delete_review'):
        raise PermissionDenied

    review = get_object_or_404(Review, pk=review_pk, movie_id=pk)
    review.delete()
    messages.success(request, 'Review deleted successfully.')
    return redirect('movies:detail', pk=pk)
