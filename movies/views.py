from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpRequest
from django.contrib import messages
from django.db.models import Avg
from .models import Movie, MovieImage, Review
from .forms import MovieForm, ReviewForm, MovieImageForm
from django.core.paginator import Paginator
from django.urls import reverse
from .decorators import perm_required


def all_movies_view(request: HttpRequest):
    query = request.GET.get("q", "").strip()
    selected_categories = [
        c for c in request.GET.getlist("category") if c in Movie.Category.values
    ]
    age = request.GET.get("age", "")

    movies = Movie.objects.annotate(avg_score=Avg("reviews__score"))
    if query:
        movies = movies.filter(title__icontains=query)
    if selected_categories:
        movies = movies.filter(category__in=selected_categories)
    if age in Movie.AgeRating.values:
        movies = movies.filter(age_rating=age)
    movies = movies.order_by("-release_year", "title")

    paginator = Paginator(movies, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "movies/all_movies.html", {
        "page_obj": page_obj,
        "total": paginator.count,
        "query": query,
        "selected_categories": selected_categories,
        "age": age,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
    })


@perm_required("movies.add_movie")
def add_movie_view(request: HttpRequest):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f'"{movie.title}" was added successfully.')
            return redirect("movies:movie_detail_view", movie_id=movie.id)
    else:
        form = MovieForm()

    return render(request, "movies/movie_form.html", {
        "form": form,
        "page_title": "Add Movie",
    })


def movie_detail_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to post a review.")
            return redirect(f"{reverse('accounts:login_view')}?next={request.path}")

        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            messages.success(request, "Thanks! Your review was posted.")
            return redirect("movies:movie_detail_view", movie_id=movie.id)
    else:
        review_form = ReviewForm()

    cast = movie.cast.order_by("name")
    reviews = movie.reviews.select_related("user__profile").order_by("-created_at")
    average_score = reviews.aggregate(Avg("score"))["score__avg"]

    return render(request, "movies/movie_detail.html", {
        "movie": movie,
        "cast": cast,
        "reviews": reviews,
        "average_score": average_score,
        "review_form": review_form,
    })


@perm_required("movies.change_movie")
def update_movie_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{movie.title}" was updated successfully.')
            return redirect("movies:movie_detail_view", movie_id=movie.id)
    else:
        form = MovieForm(instance=movie)

    return render(request, "movies/movie_form.html", {
        "form": form,
        "movie": movie,
        "page_title": f"Edit {movie.title}",
        "gallery": movie.gallery.all(),
        "gallery_form": MovieImageForm(),
    })


@perm_required("movies.delete_movie")
def delete_movie_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        title = movie.title
        movie.delete()
        messages.success(request, f'"{title}" was deleted.')
        return redirect("movies:all_movies_view")

    return render(request, "movies/movie_confirm_delete.html", {"movie": movie})


@perm_required("movies.add_movieimage")
def add_gallery_image_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        gallery_form = MovieImageForm(request.POST, request.FILES)
        if gallery_form.is_valid():
            image = gallery_form.save(commit=False)
            image.movie = movie
            image.save()
            messages.success(request, "Image added to the gallery.")
        else:
            return render(request, "movies/movie_form.html", {
                "form": MovieForm(instance=movie),
                "movie": movie,
                "page_title": f"Edit {movie.title}",
                "gallery": movie.gallery.all(),
                "gallery_form": gallery_form,
            })

    return redirect("movies:update_movie_view", movie_id=movie.id)


@perm_required("movies.delete_movieimage")
def delete_gallery_image_view(request: HttpRequest, image_id: int):
    image = get_object_or_404(MovieImage, pk=image_id)
    movie_id = image.movie.id

    if request.method == "POST":
        image.image.delete(save=False)
        image.delete()
        messages.success(request, "Image removed from the gallery.")

    return redirect("movies:update_movie_view", movie_id=movie_id)

@perm_required("movies.delete_review")
def delete_review_view(request: HttpRequest, review_id: int):
    review = get_object_or_404(Review.objects.select_related("movie", "user"), pk=review_id)
    movie_id = review.movie.id

    if request.method == "POST":
        review.delete()
        messages.success(request, "The review was deleted.")
        return redirect(f"{reverse('movies:movie_detail_view', args=[movie_id])}#reviews")

    return render(request, "movies/review_confirm_delete.html", {"review": review})