from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie, Review, MovieImage, Bookmark
from MovieSpace.actors.models import Actor
from .forms import MovieForm, ReviewForm
from django.db.models import Q
from django.db import transaction
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.views.decorators.http import require_POST


# Delete Image After Successful Transaction
def delete_image_after_commit(image):

    if image:

        storage = image.storage
        name = image.name

        transaction.on_commit(
            lambda: storage.delete(name),
            robust=True
        )


# All Movies
def all_movies(request):

    movies = Movie.objects.all().order_by('-release_year', '-id')

    search = request.GET.get('search', '').strip()
    category = request.GET.getlist('category')
    age_rating = request.GET.get('age_rating', '')

    if search:
        movies = movies.filter(
            Q(title__icontains=search) |
            Q(cast__name__icontains=search)
        ).distinct()

    if category:
        movies = movies.filter(category__in=category)

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    # Pagination
    paginator = Paginator(movies, 3)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    # Keep Search and Filters During Pagination
    query_params = request.GET.copy()
    query_params.pop('page', None)

    context = {
        'movies': page_obj,
        'page_obj': page_obj,
        'query_params': query_params.urlencode(),
        'search': search,
        'category': category,
        'age_rating': age_rating,
        'categories': Movie.Category.choices,
        'age_ratings': Movie.AgeRating.choices,
    }

    return render(request, 'movies/all_movies.html', context)


# Add Movie - Editors Only
@login_required(login_url='login')
@permission_required('movies.add_movie', raise_exception=True)
def add_movie(request):

    actors = Actor.objects.all().order_by('name')

    error = None

    if request.method == 'POST':

        form = MovieForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            try:

                with transaction.atomic():

                    movie = form.save()

            except Exception:

                error = "Something went wrong while adding the movie."

                messages.error(request, error)

            else:

                messages.success(
                    request,
                    f'{movie.title} was added successfully!'
                )

                return redirect('all_movies')

        else:

            error = "Please check the movie information."

            messages.error(request, error)

    else:

        form = MovieForm()

    return render(request, 'movies/add_movie.html', {
        'form': form,
        'actors': actors,
        'categories': Movie.Category.choices,
        'age_ratings': Movie.AgeRating.choices,
        'error': error
    })


# Movie Details
def movie_detail(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    reviews = movie.reviews.all().order_by('-created_at')

    gallery = movie.gallery.all()

    cast = movie.cast.all()

    # Check Bookmark
    is_bookmarked = False

    if request.user.is_authenticated:

        is_bookmarked = Bookmark.objects.filter(
            user=request.user,
            movie=movie
        ).exists()

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'reviews': reviews,
        'gallery': gallery,
        'cast': cast,
        'review_form': ReviewForm(),
        'is_bookmarked': is_bookmarked
    })


# Toggle Bookmark - Logged-in Users Only
@login_required(login_url='login')
@require_POST
def toggle_bookmark(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    bookmark, created = Bookmark.objects.get_or_create(
        user=request.user,
        movie=movie
    )

    if created:

        messages.success(
            request,
            'Bookmarked added'
        )

    else:

        bookmark.delete()

        messages.success(
            request,
            'Bookmark removed'
        )

    return redirect(
        'movie_detail',
        movie_id=movie.id
    )


# Add Review - Logged-in Users Only
@login_required(login_url='login')
def add_review(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':

        form = ReviewForm(request.POST)

        if form.is_valid():

            review = form.save(commit=False)

            review.movie = movie

            # Link Review to Current User
            review.user = request.user

            review.save()

            messages.success(
                request,
                'Your rating was submitted successfully!'
            )

            return redirect(
                'movie_detail',
                movie_id=movie.id
            )

        messages.error(
            request,
            'Please check your review information.'
        )

        # Check Bookmark
        is_bookmarked = Bookmark.objects.filter(
            user=request.user,
            movie=movie
        ).exists()

        return render(request, 'movies/movie_detail.html', {
            'movie': movie,
            'reviews': movie.reviews.all().order_by('-created_at'),
            'gallery': movie.gallery.all(),
            'cast': movie.cast.all(),
            'review_form': form,
            'is_bookmarked': is_bookmarked
        })

    return redirect(
        'movie_detail',
        movie_id=movie.id
    )


# Delete Review - Moderators Only
@login_required(login_url='login')
@permission_required('movies.delete_review', raise_exception=True)
@require_POST
def delete_review(request, review_id):

    review = get_object_or_404(
        Review,
        id=review_id
    )

    movie_id = review.movie.id

    try:

        with transaction.atomic():

            review.delete()

    except Exception:

        messages.error(
            request,
            'Something went wrong while deleting the review.'
        )

    else:

        messages.success(
            request,
            'Review was deleted successfully!'
        )

    return redirect(
        'movie_detail',
        movie_id=movie_id
    )


# Update Movie - Editors Only
@login_required(login_url='login')
@permission_required('movies.change_movie', raise_exception=True)
def update_movie(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    actors = Actor.objects.all().order_by('name')

    if request.method == 'POST':

        form = MovieForm(
            request.POST,
            request.FILES,
            instance=movie
        )

        if form.is_valid():

            try:

                with transaction.atomic():

                    # Update Movie Information and Cast
                    form.save()

                    # Add New Gallery Images
                    new_images = request.FILES.getlist(
                        'gallery_images'
                    )

                    for image in new_images:

                        MovieImage.objects.create(
                            movie=movie,
                            image=image
                        )

                    # Delete Selected Gallery Images
                    delete_image_ids = request.POST.getlist(
                        'delete_gallery_images'
                    )

                    images_to_delete = movie.gallery.filter(
                        id__in=delete_image_ids
                    )

                    for gallery_image in images_to_delete:

                        # Delete Physical Image After Commit
                        delete_image_after_commit(
                            gallery_image.image
                        )

                        # Delete Database Record
                        gallery_image.delete()

            except Exception:

                messages.error(
                    request,
                    'Something went wrong while updating the movie.'
                )

                return redirect(
                    'update_movie',
                    movie_id=movie_id
                )

            else:

                messages.success(
                    request,
                    f'{movie.title} was updated successfully!'
                )

                return redirect(
                    'movie_detail',
                    movie_id=movie.id
                )

        else:

            messages.error(
                request,
                'Please check the movie information.'
            )

    else:

        form = MovieForm(instance=movie)

    # Keep Selected Actors Checked
    selected_actors = [
        int(actor_id)
        for actor_id in (form['cast'].value() or [])
        if str(actor_id).isdigit()
    ]

    return render(request, 'movies/update_movie.html', {

        'form': form,

        'movie': movie,

        'actors': actors,

        'categories': Movie.Category.choices,

        'age_ratings': Movie.AgeRating.choices,

        'selected_actors': selected_actors,

        'gallery': movie.gallery.all()

    })


# Delete Movie - Editors Only
@login_required(login_url='login')
@permission_required('movies.delete_movie', raise_exception=True)
def delete_movie(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':

        movie_title = movie.title

        try:

            with transaction.atomic():

                # Delete Gallery Image Files After Commit
                for gallery_image in movie.gallery.all():

                    delete_image_after_commit(
                        gallery_image.image
                    )

                # Delete Featured Image After Commit
                delete_image_after_commit(
                    movie.featured_image
                )

                # Delete Movie and Related Database Records
                movie.delete()

        except Exception:

            messages.error(
                request,
                'Something went wrong while deleting the movie.'
            )

            return redirect(
                'movie_detail',
                movie_id=movie_id
            )

        else:

            messages.success(
                request,
                f'{movie_title} was deleted successfully!'
            )

            return redirect('all_movies')

    return render(request, 'movies/delete_movie.html', {
        'movie': movie
    })


# Add Gallery Images - Editors Only
@login_required(login_url='login')
@permission_required('movies.change_movie', raise_exception=True)
def add_gallery_image(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':

        images = request.FILES.getlist('images')

        if images:

            try:

                with transaction.atomic():

                    for image in images:

                        MovieImage.objects.create(
                            movie=movie,
                            image=image
                        )

            except Exception:

                messages.error(
                    request,
                    'Something went wrong while adding gallery images.'
                )

            else:

                messages.success(
                    request,
                    'Gallery images were added successfully!'
                )

        else:

            messages.warning(
                request,
                'Please select at least one image.'
            )

    return redirect(
        'movie_detail',
        movie_id=movie.id
    )


# Delete Gallery Image - Editors Only
@login_required(login_url='login')
@permission_required('movies.change_movie', raise_exception=True)
@require_POST
def delete_gallery_image(request, image_id):

    gallery_image = get_object_or_404(
        MovieImage,
        id=image_id
    )

    movie_id = gallery_image.movie.id

    try:

        with transaction.atomic():

            # Delete Physical Image After Commit
            delete_image_after_commit(
                gallery_image.image
            )

            # Delete Database Record
            gallery_image.delete()

    except Exception:

        messages.error(
            request,
            'Something went wrong while deleting the image.'
        )

    else:

        messages.success(
            request,
            'Gallery image was deleted successfully!'
        )

    return redirect(
        'movie_detail',
        movie_id=movie_id
    )