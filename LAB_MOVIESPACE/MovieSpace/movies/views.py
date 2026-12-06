from django.shortcuts import render, redirect, get_object_or_404

from .models import Movie, Review, MovieImage

from MovieSpace.actors.models import Actor

from .forms import MovieForm, ReviewForm

from django.db.models import Q


# All Movies
def all_movies(request):

    movies = Movie.objects.all().order_by('-release_year')

    search = request.GET.get('search', '').strip()
    category = request.GET.get('category', '')
    age_rating = request.GET.get('age_rating', '')

    if search:
        movies = movies.filter(
            Q(title__icontains=search) |
            Q(cast__name__icontains=search)
        ).distinct()

    if category:
        movies = movies.filter(category=category)

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    context = {
        'movies': movies,
        'search': search,
        'category': category,
        'age_rating': age_rating,
        'categories': Movie.Category.choices,
        'age_ratings': Movie.AgeRating.choices,
    }

    return render(request, 'movies/all_movies.html', context)


# Add Movie
def add_movie(request):

    actors = Actor.objects.all().order_by('name')

    error = None

    if request.method == 'POST':

        form = MovieForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            form.save()

            return redirect('all_movies')

        else:
            error = "Please check the movie information."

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

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'reviews': reviews,
        'gallery': gallery,
        'cast': cast
    })


# Add Review
def add_review(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':

        form = ReviewForm(request.POST)

        if form.is_valid():

            review = form.save(commit=False)

            review.movie = movie

            review.save()

            return redirect(
                'movie_detail',
                movie_id=movie.id
            )

        return render(request, 'movies/movie_detail.html', {
            'movie': movie,
            'reviews': movie.reviews.all().order_by('-created_at'),
            'gallery': movie.gallery.all(),
            'cast': movie.cast.all(),
            'review_form': form
        })

    return redirect(
        'movie_detail',
        movie_id=movie.id
    )


# Update Movie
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

            # Update Movie Information and Cast
            form.save()

            # Add New Gallery Images
            new_images = request.FILES.getlist('gallery_images')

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

                # Delete Physical Image File
                if gallery_image.image:
                    gallery_image.image.delete(save=False)

                # Delete Database Record
                gallery_image.delete()

            return redirect(
                'movie_detail',
                movie_id=movie.id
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


# Delete Movie
def delete_movie(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':

        # Delete Gallery Image Files
        for gallery_image in movie.gallery.all():

            if gallery_image.image:
                gallery_image.image.delete(save=False)

        # Delete Featured Image
        if movie.featured_image:
            movie.featured_image.delete(save=False)

        # Delete Movie and Related Database Records
        movie.delete()

        return redirect('all_movies')

    return render(request, 'movies/delete_movie.html', {
        'movie': movie
    })


# Add Gallery Images
def add_gallery_image(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'POST':

        images = request.FILES.getlist('images')

        for image in images:

            MovieImage.objects.create(
                movie=movie,
                image=image
            )

    return redirect(
        'movie_detail',
        movie_id=movie.id
    )


# Delete Gallery Image
def delete_gallery_image(request, image_id):

    gallery_image = get_object_or_404(
        MovieImage,
        id=image_id
    )

    movie_id = gallery_image.movie.id

    if request.method == 'POST':

        # Delete Physical Image File
        if gallery_image.image:
            gallery_image.image.delete(save=False)

        # Delete Database Record
        gallery_image.delete()

    return redirect(
        'movie_detail',
        movie_id=movie_id
    )