from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.db.models import Avg
from .models import Movie, MovieImage, Review
from .forms import MovieForm, ReviewForm, GalleryUploadForm


def all_movies(request: HttpRequest):
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    age_rating = request.GET.get("age_rating", "")

    movies = Movie.objects.annotate(avg_score=Avg("reviews__score"))

    if q:
        movies = movies.filter(title__icontains=q)

    if category in Movie.Category.values:
        movies = movies.filter(category=category)
    else:
        category = ""

    if age_rating in Movie.AgeRating.values:
        movies = movies.filter(age_rating=age_rating)
    else:
        age_rating = ""

    movies = movies.order_by("-release_year", "title")

    return render(request, "movies/all_movies.html", {
        "movies": movies,
        "q": q,
        "category": category,
        "age_rating": age_rating,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "is_filtered": bool(q or category or age_rating),
    })


def movie_detail(request: HttpRequest, movie_id: int):
    movie = Movie.objects.filter(id=movie_id).first()
    if movie is None:
        return redirect("movies:all_movies")

    if request.method == "POST":
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.save()
            return redirect("movies:movie_detail", movie_id=movie.id)
    else:
        review_form = ReviewForm()

    reviews = movie.reviews.order_by("-created_at")

    return render(request, "movies/movie_detail.html", {
        "movie": movie,
        "cast": movie.cast.order_by("name"),
        "gallery": movie.gallery.all(),
        "reviews": reviews,
        "avg_score": reviews.aggregate(avg=Avg("score"))["avg"],
        "review_form": review_form,
        "score_choices": [(value, label.split(" - ")[1]) for value, label in reversed(Review.SCORE_CHOICES)],
    })


def add_movie(request: HttpRequest):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            return redirect("movies:movie_detail", movie_id=movie.id)
    else:
        form = MovieForm()

    return render(request, "movies/movie_form.html", {
        "form": form,
        "is_edit": False,
    })


def update_movie(request: HttpRequest, movie_id: int):
    movie = Movie.objects.filter(id=movie_id).first()
    if movie is None:
        return redirect("movies:all_movies")

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            return redirect("movies:movie_detail", movie_id=movie.id)
    else:
        form = MovieForm(instance=movie)

    return render(request, "movies/movie_form.html", {
        "form": form,
        "movie": movie,
        "is_edit": True,
        "gallery": movie.gallery.all(),
        "gallery_form": GalleryUploadForm(),
    })


def add_gallery_image(request: HttpRequest, movie_id: int):
    movie = Movie.objects.filter(id=movie_id).first()
    if movie is None:
        return redirect("movies:all_movies")

    if request.method != "POST":
        return redirect("movies:update_movie", movie_id=movie.id)

    gallery_form = GalleryUploadForm(request.POST, request.FILES)
    if gallery_form.is_valid():
        for image in gallery_form.cleaned_data["images"]:
            MovieImage.objects.create(movie=movie, image=image)
        return redirect("movies:update_movie", movie_id=movie.id)

    return render(request, "movies/movie_form.html", {
        "form": MovieForm(instance=movie),
        "movie": movie,
        "is_edit": True,
        "gallery": movie.gallery.all(),
        "gallery_form": gallery_form,
    })


def delete_gallery_image(request: HttpRequest, movie_id: int, image_id: int):
    if request.method == "POST":
        gallery_image = MovieImage.objects.filter(id=image_id, movie_id=movie_id).first()
        if gallery_image is not None:
            gallery_image.image.delete(save=False)
            gallery_image.delete()

    return redirect("movies:update_movie", movie_id=movie_id)


def delete_movie(request: HttpRequest, movie_id: int):
    movie = Movie.objects.filter(id=movie_id).first()
    if movie is None:
        return redirect("movies:all_movies")

    if request.method == "POST":
        movie.delete()
        return redirect("movies:all_movies")

    return render(request, "movies/movie_confirm_delete.html", {
        "movie": movie,
    })