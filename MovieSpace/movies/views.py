from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie, MovieImage
from .forms import MovieForm, ReviewForm, GalleryImageForm


def movie_list(request):
    q = request.GET.get('q', '').strip()
    selected_categories = request.GET.getlist('category')
    age_rating = request.GET.get('age_rating', '')

    movies = Movie.objects.annotate(
        avg_rating=Avg('reviews__score')
    ).order_by('-release_year', 'title', 'id')

    if q:
        movies = movies.filter(title__icontains=q)

    if selected_categories:
        category_filter = Q()
        for category in selected_categories:
            category_filter |= Q(category=category)   
        movies = movies.filter(category_filter)

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    paginator = Paginator(movies, 5)
    page_obj = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)
    query = params.urlencode()

    return render(request, 'movies/movie_list.html', {
        'page_obj': page_obj,
        'query': query,
        'q': q,
        'selected_categories': selected_categories,
        'age_rating': age_rating,
        'categories': Movie.CATEGORY_CHOICES,
        'age_ratings': Movie.AGE_RATING_CHOICES,
    })


def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.movie = movie
            review.save()
            messages.success(request, 'Your review was posted.')
            return redirect('movies:detail', movie_id=movie.id)
        messages.error(request, 'Please fix the errors in the review form.')
    else:
        form = ReviewForm()

    average_rating = movie.reviews.aggregate(avg=Avg('score'))['avg']

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'cast': movie.cast.all(),
        'gallery': movie.gallery_images.all(),
        'reviews': movie.reviews.order_by('-created_at'),
        'average_rating': average_rating,
        'form': form,
    })


def movie_add(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f'Movie "{movie.title}" was added successfully.')
            return redirect('movies:detail', movie_id=movie.id)
        messages.error(request, 'Please fix the errors below.')
    else:
        form = MovieForm()
    return render(request, 'movies/movie_form.html', {
        'form': form,
        'page_title': 'Add Movie',
        'submit_label': 'Add Movie',
    })


def edit_context(movie, form, gallery_form):
    return {
        'form': form,
        'movie': movie,
        'page_title': 'Edit Movie',
        'submit_label': 'Save Changes',
        'gallery': movie.gallery_images.all(),
        'gallery_form': gallery_form,
    }


def movie_edit(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, f'Movie "{movie.title}" was updated successfully.')
            return redirect('movies:detail', movie_id=movie.id)
        messages.error(request, 'Please fix the errors below.')
    else:
        form = MovieForm(instance=movie)
    return render(request, 'movies/movie_form.html',
                  edit_context(movie, form, GalleryImageForm()))


def movie_delete(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    if request.method == 'POST':
        title = movie.title
        movie.delete()
        messages.success(request, f'Movie "{title}" was deleted.')
        return redirect('movies:list')
    return render(request, 'movies/movie_confirm_delete.html', {'movie': movie})


def gallery_add(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    if request.method == 'POST':
        gallery_form = GalleryImageForm(request.POST, request.FILES)
        if gallery_form.is_valid():
            image = gallery_form.save(commit=False)
            image.movie = movie
            image.save()
            messages.success(request, 'Gallery image added.')
            return redirect('movies:edit', movie_id=movie.id)
        messages.error(request, 'Could not add the image. Please fix the error below.')
        return render(request, 'movies/movie_form.html',
                      edit_context(movie, MovieForm(instance=movie), gallery_form))
    return redirect('movies:edit', movie_id=movie.id)


def gallery_delete(request, image_id):
    image = get_object_or_404(MovieImage, id=image_id)
    movie_id = image.movie.id
    if request.method == 'POST':
        image.delete()
        messages.success(request, 'Gallery image removed.')
    return redirect('movies:edit', movie_id=movie_id)