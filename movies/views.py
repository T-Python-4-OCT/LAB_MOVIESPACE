from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Avg
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import permission_required
from .forms import MovieForm, ReviewForm, MovieImageForm
from .models import Movie, MovieImage, Review

MOVIES_PER_PAGE = 3


def movie_list(request):
    query = request.GET.get('q', '').strip()
    selected_categories = [c for c in request.GET.getlist('category') if c]
    age_rating = request.GET.get('age_rating', '')

    # avg_score is used to show the rating on every movie card
    movies = Movie.objects.annotate(avg_score=Avg('reviews__score')).order_by('-release_year', 'title')

    if query:
        movies = movies.filter(title__icontains=query)
    if selected_categories:
        movies = movies.filter(category__in=selected_categories)
    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    paginator = Paginator(movies, MOVIES_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'movies/movie_list.html', {
        'movies': page_obj,
        'page_obj': page_obj,
        'page_range': paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1),
        'query': query,
        'selected_categories': selected_categories,
        'age_rating': age_rating,
        'is_filtered': bool(query or selected_categories or age_rating),
        'categories': Movie.CATEGORY_CHOICES,
        'age_ratings': Movie.AGE_RATING_CHOICES,
    })


def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        # Only logged-in users can review and rate
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to write a review.')
            return redirect_to_login(request.get_full_path())

        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            messages.success(request, 'Thanks! Your review was posted.')
            return redirect('movies:movie_detail', movie_id=movie.id)
        messages.error(request, 'Your review was not posted. Choose a score and write your review.')
    else:
        review_form = ReviewForm()

    reviews = movie.reviews.select_related('user').order_by('-created_at')
    avg_score = reviews.aggregate(Avg('score'))['score__avg']

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'cast': movie.cast.all().order_by('name'),
        'images': movie.images.all(),
        'reviews': reviews,
        'avg_score': avg_score,
        'review_form': review_form,
    })


@permission_required('movies.add_movie', 'movies:movie_list')
def movie_create(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f'"{movie.title}" was added.')
            return redirect('movies:movie_detail', movie_id=movie.id)
        messages.error(request, 'The movie was not saved. Please fix the fields marked below.')
    else:
        form = MovieForm()

    return render(request, 'movies/movie_form.html', {
        'form': form,
        'title': 'Add Movie',
    })


@permission_required('movies.change_movie', 'movies:movie_list')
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
        messages.error(request, 'Your changes were not saved. Please fix the fields marked below.')
    else:
        form = MovieForm(instance=movie)

    return render(request, 'movies/movie_form.html', {
        'form': form,
        'title': 'Edit Movie',
        'movie': movie,
        'images': movie.images.all(),
        'image_form': MovieImageForm(),
    })


@permission_required('movies.delete_movie', 'movies:movie_list')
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


@permission_required('movies.change_movie', 'movies:movie_list')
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
    messages.error(request, 'The image was not added. Choose an image file to upload.')
    return render(request, 'movies/movie_form.html', {
        'form': MovieForm(instance=movie),
        'title': 'Edit Movie',
        'movie': movie,
        'images': movie.images.all(),
        'image_form': image_form,
    })


@permission_required('movies.change_movie', 'movies:movie_list')
def gallery_delete(request, image_id):
    movie_image = get_object_or_404(MovieImage, id=image_id)
    movie_id = movie_image.movie.id

    if request.method == 'POST':
        movie_image.image.delete(save=False)
        movie_image.delete()
        messages.success(request, 'Image removed from the gallery.')

    return redirect('movies:movie_update', movie_id=movie_id)


@login_required
def review_delete(request, review_id):
    """A user can delete their own review. Moderators (and admins) can delete any review."""
    review = get_object_or_404(Review, id=review_id)
    movie_id = review.movie.id

    if request.method == 'POST':
        is_author = review.user == request.user
        if is_author or request.user.has_perm('movies.delete_review'):
            review.delete()
            messages.success(request, 'Your review was deleted.' if is_author else 'The review was deleted.')
        else:
            messages.error(request, 'You can only delete your own reviews.')

    return redirect('movies:movie_detail', movie_id=movie_id)
