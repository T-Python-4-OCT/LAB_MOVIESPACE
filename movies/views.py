from django.db.models import Avg
from django.http import HttpRequest
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MovieForm, MovieImageForm, ReviewForm
from .models import Movie, MovieImage


def all_movies_view(request: HttpRequest):
    search = request.GET.get("search", "").strip()
    category = request.GET.get("category", "")
    age_rating = request.GET.get("age_rating", "")

    movies = Movie.objects.all().order_by("-release_year")

    if search:
        movies = movies.filter(title__icontains=search)

    if category:
        movies = movies.filter(category=category)

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    context = {
        "movies": movies,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "search": search,
        "selected_category": category,
        "selected_age_rating": age_rating,
    }
    return render(request, "movies/all_movies.html", context)


def movie_detail_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.save()
            return redirect("movies:movie_detail_view", movie_id=movie.id)
    else:
        review_form = ReviewForm()

    cast = movie.cast.all().order_by("name")
    reviews = movie.reviews.all().order_by("-created_at")
    gallery = movie.gallery.all()
    average_score = reviews.aggregate(Avg("score"))["score__avg"]

    context = {
        "movie": movie,
        "cast": cast,
        "reviews": reviews,
        "gallery": gallery,
        "average_score": average_score,
        "review_form": review_form,
    }
    return render(request, "movies/movie_detail.html", context)


def new_movie_view(request: HttpRequest):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            return redirect("movies:movie_detail_view", movie_id=movie.id)
    else:
        form = MovieForm()

    context = {
        "form": form,
        "title": "Add Movie",
        "button": "Add Movie",
    }
    return render(request, "movies/movie_form.html", context)


def update_movie_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            return redirect("movies:movie_detail_view", movie_id=movie.id)
    else:
        form = MovieForm(instance=movie)

    context = {
        "form": form,
        "movie": movie,
        "gallery": movie.gallery.all(),
        "title": "Edit Movie",
        "button": "Save Changes",
    }
    return render(request, "movies/movie_form.html", context)


def delete_movie_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        movie.delete()
        return redirect("movies:all_movies_view")

    context = {
        "movie": movie,
    }
    return render(request, "movies/movie_delete.html", context)


def add_gallery_images_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        for uploaded_file in request.FILES.getlist("images"):
            image_form = MovieImageForm(files={"image": uploaded_file})
            if image_form.is_valid():
                movie_image = image_form.save(commit=False)
                movie_image.movie = movie
                movie_image.save()

    return redirect("movies:update_movie_view", movie_id=movie.id)


def delete_gallery_image_view(request: HttpRequest, image_id: int):
    movie_image = get_object_or_404(MovieImage, id=image_id)
    movie_id = movie_image.movie.id

    if request.method == "POST":
        movie_image.image.delete(save=False)
        movie_image.delete()

    return redirect("movies:update_movie_view", movie_id=movie_id)

