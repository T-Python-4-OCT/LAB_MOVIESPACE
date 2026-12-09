
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Count, Avg
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Movie, Review, MovieImage
from .forms import MovieForm, ReviewForm
from actors.models import Actor
from django.contrib.auth.decorators import login_required
from django.db import transaction, IntegrityError
from .models import Bookmark

def manage_movies(request):
    search_query = request.GET.get('search', '').strip()

    movies = Movie.objects.all().order_by('-release_year')

    if search_query:
        movies = movies.filter(title__icontains=search_query)

    return render(request, 'movies/manage_movies.html', {
        'movies': movies,
        'search_query': search_query,
    })


def add_movie(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)

        if form.is_valid():
            movie = form.save()

            gallery_images = request.FILES.getlist('gallery_images')

            for image in gallery_images:
                MovieImage.objects.create(
                    movie=movie,
                    image=image
                )

            messages.success(
                request,
                f'"{movie.title}" has been added successfully!'
            )

            return redirect('manage_movies')

        messages.error(request, 'Please correct the errors in the form.')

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
            movie = form.save()

            gallery_images = request.FILES.getlist('gallery_images')

            for image in gallery_images:
                MovieImage.objects.create(
                    movie=movie,
                    image=image
                )

            messages.success(
                request,
                f'"{movie.title}" has been updated successfully!'
            )

            return redirect('manage_movies')

        messages.error(request, 'Please correct the errors in the form.')

    else:
        form = MovieForm(instance=movie)

    return render(request, 'movies/movie_form.html', {
        'form': form,
        'page_title': 'Edit Movie'
    })


def delete_movie(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        movie_title = movie.title
        movie.delete()

        messages.success(
            request,
            f'"{movie_title}" has been deleted successfully!'
        )

        return redirect('manage_movies')

    return render(request, 'movies/confirm_delete.html', {
        'movie': movie
    })


def home(request):
    recent_movies = Movie.objects.annotate(
        average_rating=Avg('reviews__score')
    ).order_by('-id')[:8]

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
            'reviews__user',
            'gallery_images'
        ).annotate(
            average_rating=Avg('reviews__score')
        ),
        id=movie_id
    )

    is_bookmarked = False

    if request.user.is_authenticated:
        is_bookmarked = Bookmark.objects.filter(
            user=request.user,
            movie=movie
        ).exists()

    if request.method == 'POST':

        if not request.user.is_authenticated:
            messages.warning(
                request,
                'You must sign in to submit a review.'
            )
            return redirect('accounts:sign_in')

        review_form = ReviewForm(request.POST)

        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()

            messages.success(
                request,
                'Your review has been submitted successfully!'
            )

            return redirect('movie_detail', movie_id=movie.id)

        messages.error(
            request,
            'Please correct the errors in your review.'
        )

    else:
        review_form = ReviewForm()

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'review_form': review_form,
        'is_bookmarked': is_bookmarked,
    })


def all_movies(request):
    movies = Movie.objects.annotate(
        average_rating=Avg('reviews__score')
    ).order_by('-release_year')

    search_query = request.GET.get('search', '').strip()
    selected_categories = request.GET.getlist('category')
    selected_age_rating = request.GET.get('age_rating', '')

    if search_query:
        movies = movies.filter(title__icontains=search_query)

    if selected_categories:
        movies = movies.filter(category__in=selected_categories)

    if selected_age_rating:
        movies = movies.filter(age_rating=selected_age_rating)

    paginator = Paginator(movies, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'movies/all_movies.html', {
        'movies': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'selected_categories': selected_categories,
        'selected_age_rating': selected_age_rating,
        'categories': Movie.Category_Choices,
        'age_ratings': Movie.Age_Rating_Choices,
    })


@require_POST
def delete_movie_image(request, movie_id, image_id):
    gallery_image = get_object_or_404(
        MovieImage,
        id=image_id,
        movie_id=movie_id
    )

    gallery_image.delete()

    messages.success(
        request,
        'Gallery image has been deleted successfully!'
    )

    return redirect('edit_movie', movie_id=movie_id)



@login_required
def toggle_bookmark(request, movie_id):
    if request.method != 'POST':
        return redirect('movie_detail', movie_id=movie_id)

    movie = get_object_or_404(Movie, id=movie_id)

    with transaction.atomic():
        bookmark = Bookmark.objects.filter(
            user=request.user,
            movie=movie
        ).first()

        if bookmark:
            bookmark.delete()
            messages.success(
                request,
                f'"{movie.title}" removed from your bookmarks.'
            )
        else:
            Bookmark.objects.get_or_create(
                user=request.user,
                movie=movie
            )
            messages.success(
                request,
                f'"{movie.title}" added to your bookmarks.'
            )

    return redirect('movie_detail', movie_id=movie.id)


@login_required
def my_bookmarks(request):

    bookmarks = Bookmark.objects.filter(
        user=request.user
    ).select_related(
        'movie'
    ).order_by('-created_at')

    return render(request, 'movies/my_bookmarks.html', {
        'bookmarks': bookmarks
    })
