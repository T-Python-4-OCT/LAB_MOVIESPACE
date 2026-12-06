from django.shortcuts import render, redirect, get_object_or_404

from .models import Movie, Review, MovieImage

from MovieSpace.actors.models import Actor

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

        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        release_year = request.POST.get('release_year', '')
        category = request.POST.get('category', '')
        age_rating = request.POST.get('age_rating', '')
        featured_image = request.FILES.get('featured_image')

        selected_actors = request.POST.getlist('cast')

        if not title or not description or not release_year:
            error = "Please fill in all required fields."

        elif not release_year.isdigit():
            error = "Please enter a valid release year."

        elif category not in Movie.Category.values:
            error = "Please select a valid category."

        elif age_rating not in Movie.AgeRating.values:
            error = "Please select a valid age rating."

        elif not featured_image:
            error = "Please upload a featured image."

        else:

            movie = Movie.objects.create(
                title=title,
                description=description,
                release_year=int(release_year),
                category=category,
                age_rating=age_rating,
                featured_image=featured_image
            )

            movie.cast.set(
                Actor.objects.filter(id__in=selected_actors)
            )

            return redirect('all_movies')

    return render(request, 'movies/add_movie.html', {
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

        # Review text is optional
        text = request.POST.get('text', '').strip()

        # Star rating is required
        score = request.POST.get('score', '')

        # Save rating even without a comment
        if score in ['1', '2', '3', '4', '5']:

            Review.objects.create(
                movie=movie,
                text=text,
                score=int(score)
            )

    return redirect('movie_detail', movie_id=movie.id)


# Update Movie
def update_movie(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    actors = Actor.objects.all().order_by('name')

    selected_actors = list(
        movie.cast.values_list('id', flat=True)
    )

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        release_year = request.POST.get('release_year', '')
        category = request.POST.get('category', '')
        age_rating = request.POST.get('age_rating', '')

        selected_actors = request.POST.getlist('cast')

        # Selected Gallery Images to Delete
        delete_image_ids = request.POST.getlist(
            'delete_gallery_images'
        )

        if (
            title and description and release_year.isdigit()
            and category in Movie.Category.values
            and age_rating in Movie.AgeRating.values
        ):

            # Update Movie Information
            movie.title = title
            movie.description = description
            movie.release_year = int(release_year)
            movie.category = category
            movie.age_rating = age_rating

            # Update Featured Image
            image = request.FILES.get('featured_image')

            if image:
                movie.featured_image = image

            movie.save()

            # Update Cast
            movie.cast.set(
                Actor.objects.filter(id__in=selected_actors)
            )

            # Add New Gallery Images
            new_images = request.FILES.getlist('gallery_images')

            for image in new_images:

                MovieImage.objects.create(
                    movie=movie,
                    image=image
                )

            # Delete Selected Gallery Images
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

    return render(request, 'movies/update_movie.html', {

        'movie': movie,

        'actors': actors,

        'categories': Movie.Category.choices,

        'age_ratings': Movie.AgeRating.choices,

        'selected_actors': selected_actors,

        # Display Existing Gallery Images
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