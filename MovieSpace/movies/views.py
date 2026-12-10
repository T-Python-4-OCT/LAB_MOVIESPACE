from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie, MovieImage, Review
from .forms import MovieForm, ReviewForm, MovieImageForm
from django.core.paginator import Paginator
from django.db.models import Avg
from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.core.exceptions import PermissionDenied
from accounts.models import Bookmark

def all_movies(request):
    movies = Movie.objects.annotate(
        average_rating=Avg('reviews__score')
    ).order_by('id')

    search = request.GET.get('search', '')
    category = request.GET.getlist('category')
    age_rating = request.GET.get('age_rating', '')

    if search:
        movies = movies.filter(title__icontains=search)

    if category:
        movies = movies.filter(category__in=category)

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    paginator = Paginator(movies, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'movies/all_movies.html', {
        'movies': page_obj,
        'page_obj': page_obj,
        'search': search,
        'category': category,
        'age_rating': age_rating,
        'categories': Movie.CategoryChoices.choices,
        'age_ratings': Movie.AgeRatingChoices.choices
    })

def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    form = ReviewForm()

    is_bookmarked = False

    if request.user.is_authenticated:
        is_bookmarked = Bookmark.objects.filter(
            user=request.user,
            movie=movie
        ).exists()

    if request.method == 'POST':

        if not request.user.is_authenticated:
            messages.error(request, 'Please sign in to add a review.')
            return redirect('accounts:signin')

        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            messages.success(request, 'Review added successfully!')
            return redirect('movies:movie_detail', movie_id=movie.id)

    average_rating = movie.reviews.aggregate(Avg('score'))['score__avg']

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'form': form,
        'reviews': movie.reviews.order_by('-created_at'),
        'images': MovieImage.objects.filter(movie=movie),
        'average_rating': average_rating,
        'is_bookmarked': is_bookmarked
    })

@permission_required('movies.add_movie', raise_exception=True)
def add_movie(request):
    form = MovieForm()

    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, 'Movie added successfully!')
            return redirect('movies:all_movies')

    return render(request, 'movies/movie_form.html', {
        'form': form,
        'title': 'Add Movie'
    })


@permission_required('movies.change_movie', raise_exception=True)
def edit_movie(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    form = MovieForm(instance=movie)
    image_form = MovieImageForm()

    if request.method == 'POST':

        if 'save_movie' in request.POST:
            form = MovieForm(request.POST, request.FILES, instance=movie)

            if form.is_valid():
                form.save()
                messages.success(request, 'Movie updated successfully!')
                return redirect('movies:movie_detail', movie_id=movie.id)

        elif 'add_image' in request.POST:

            if not request.user.has_perm('movies.add_movieimage'):
                raise PermissionDenied

            image_form = MovieImageForm(request.POST, request.FILES)

            if image_form.is_valid():
                image = image_form.save(commit=False)
                image.movie = movie
                image.save()
                messages.success(request, 'Image added successfully!')
                return redirect('movies:edit_movie', movie_id=movie.id)

    return render(request, 'movies/movie_form.html', {
        'movie': movie,
        'form': form,
        'image_form': image_form,
        'images': MovieImage.objects.filter(movie=movie),
        'title': 'Edit Movie'
    })

@permission_required('movies.delete_movie', raise_exception=True)
def delete_movie(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        movie.delete()
        messages.success(request, 'Movie deleted successfully!')
        return redirect('movies:all_movies')

    return render(request, 'movies/delete_movie.html', {
        'movie': movie
    })


@permission_required('movies.delete_movieimage', raise_exception=True)
def delete_movie_image(request, movie_id, image_id):
    image = get_object_or_404(
        MovieImage, id=image_id, movie_id=movie_id
    )

    if request.method == 'POST':
        image.delete()
        messages.success(request, 'Image deleted successfully!')

    return redirect('movies:edit_movie', movie_id=movie_id)
@permission_required('movies.delete_review', raise_exception=True)
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id)
    movie_id = review.movie.id

    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Review deleted successfully!')

    return redirect('movies:movie_detail', movie_id=movie_id)