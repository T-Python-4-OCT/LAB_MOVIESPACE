from django.contrib import messages
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Avg, Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST, require_safe
from .models import Movie, MovieImage, Review
from .forms import MovieForm, ReviewForm, GalleryForm


def movie_permission(action):
    def decorate(view):
        @login_required
        @wraps(view)
        def checked(request, *args, **kwargs):
            user = request.user
            if user.is_superuser or (user.is_staff and user.has_perm(f'movies.{action}_movie')):
                return view(request, *args, **kwargs)
            raise PermissionDenied
        return checked
    return decorate


@require_safe
def movie_list(request):
    q = request.GET.get('q', '').strip()
    selected_categories = [value for value in request.GET.getlist('category') if value]
    age_rating = request.GET.get('age_rating', '')
    movies = Movie.objects.annotate(average_score=Avg('reviews__score')).order_by('-release_year', 'title', 'pk')
    if q:
        movies = movies.filter(title__icontains=q)
    if selected_categories:
        movies = movies.filter(category__in=selected_categories)
    if age_rating:
        movies = movies.filter(age_rating=age_rating)
    page = Paginator(movies, 6).get_page(request.GET.get('page'))
    return render(
        request,
        'movies/list.html',
        {
            'movies': page.object_list,
            'page': page,
            'q': q,
            'selected_categories': selected_categories,
            'category_labels': [label for value, label in Movie.CATEGORY_CHOICES if value in selected_categories],
            'age_rating': age_rating,
            'categories': Movie.CATEGORY_CHOICES,
            'age_ratings': Movie.AGE_CHOICES,
        },
    )


@require_http_methods(['GET', 'HEAD', 'POST'])
def movie_detail(request, pk):
    if request.method == 'POST' and not request.user.is_authenticated:
        return redirect_to_login(request.path)
    movie = get_object_or_404(Movie.objects.annotate(average_score=Avg('reviews__score')).prefetch_related('cast', 'images', Prefetch('reviews', queryset=Review.objects.select_related('author'))), pk=pk)
    form = ReviewForm(request.POST if request.method == "POST" else None)
    if request.method == 'POST' and form.is_valid():
        review = form.save(commit=False)
        review.author = request.user
        review.movie = movie
        review.save()
        messages.success(request, 'Your review was published.')
        return redirect(reverse('movies:detail', args=[pk]) + f'#review-{review.pk}')
    return render(request, 'movies/detail.html', {'movie': movie, 'form': form})


@movie_permission('add')
@require_http_methods(['GET', 'HEAD', 'POST'])
def movie_create(request):
    form = MovieForm(request.POST if request.method == "POST" else None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        movie = form.save()
        messages.success(request, f"Added {movie}.")
        return redirect(movie)
    return render(
        request,
        'movies/form.html',
        {
            'form': form,
            'heading': 'Add a movie',
            'gallery_form': GalleryForm(),
        },
    )


@movie_permission('change')
@require_http_methods(['GET', 'HEAD', 'POST'])
def movie_edit(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    form = MovieForm(instance=movie)
    gallery_form = GalleryForm()
    if request.method == 'POST':
        if request.POST.get('action') == 'gallery_add':
            gallery_form = GalleryForm(request.POST, request.FILES)
            if movie.images.count() >= 4:
                gallery_form.add_error(None, 'Gallery full. Remove an image to add another.')
            elif gallery_form.is_valid():
                image = gallery_form.save(commit=False)
                image.movie = movie
                image.save()
                messages.success(request, 'Gallery image added.')
                return redirect(reverse('movies:edit', args=[pk]) + '#gallery')
        else:
            form = MovieForm(request.POST, request.FILES, instance=movie)
            if form.is_valid():
                movie = form.save()
                messages.success(request, f'Updated {movie}.')
                return redirect(movie)
    return render(
        request,
        'movies/form.html',
        {
            'form': form,
            'movie': movie,
            'heading': 'Edit movie',
            'gallery_form': gallery_form,
        },
    )


@movie_permission('change')
@require_POST
def gallery_delete(request, pk, image_pk):
    image = get_object_or_404(MovieImage, pk=image_pk, movie_id=pk)
    image.delete()
    messages.success(request, 'Gallery image removed.')
    return redirect(reverse('movies:edit', args=[pk]) + '#gallery')


@movie_permission('delete')
@require_http_methods(['GET', 'HEAD', 'POST'])
def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == 'POST':
        movie.delete()
        messages.success(request, f"Deleted {movie}.")
        return redirect('movies:list')
    return render(request, 'shared/confirm_delete.html', {'object': movie, 'kind': 'movie'})
