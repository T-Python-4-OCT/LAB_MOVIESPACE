from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie, MovieImage
from .forms import MovieForm, ReviewForm, GalleryImageForm


def movie_list(request):
    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    age_rating = request.GET.get('age_rating', '')

    movies = Movie.objects.all().order_by('-release_year', 'title')
    if q:
        movies = movies.filter(title__icontains=q)
    if category:
        movies = movies.filter(category=category)
    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    return render(request, 'movies/movie_list.html', {
        'movies': movies,
        'q': q,
        'category': category,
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
            return redirect('movies:detail', movie_id=movie.id)
    else:
        form = ReviewForm()

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'cast': movie.cast.all(),
        'gallery': movie.gallery_images.all(),
        'reviews': movie.reviews.order_by('-created_at'),
        'form': form,
    })


def movie_add(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            return redirect('movies:detail', movie_id=movie.id)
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
            return redirect('movies:detail', movie_id=movie.id)
    else:
        form = MovieForm(instance=movie)
    return render(request, 'movies/movie_form.html',
                  edit_context(movie, form, GalleryImageForm()))


def movie_delete(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    if request.method == 'POST':
        movie.delete()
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
            return redirect('movies:edit', movie_id=movie.id)
        return render(request, 'movies/movie_form.html',
                      edit_context(movie, MovieForm(instance=movie), gallery_form))
    return redirect('movies:edit', movie_id=movie.id)


def gallery_delete(request, image_id):
    image = get_object_or_404(MovieImage, id=image_id)
    movie_id = image.movie.id
    if request.method == 'POST':
        image.delete()
    return redirect('movies:edit', movie_id=movie_id)