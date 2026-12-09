from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Avg, Count
from django.http import HttpRequest
from django.shortcuts import get_object_or_404, redirect, render

from main.decorators import admin_required

from .forms import MovieForm, MovieImageForm, ReviewForm
from .models import Movie, MovieImage


def all_movies_view(request: HttpRequest):
    search = request.GET.get("search", "").strip()
    selected_categories = request.GET.getlist("category")
    age_rating = request.GET.get("age_rating", "")

    movies = Movie.objects.annotate(average_score=Avg("reviews__score")).order_by("-release_year", "title")

    if search:
        movies = movies.filter(title__icontains=search)

    valid_categories = [value for value, label in Movie.Category.choices]
    selected_categories = [c for c in selected_categories if c in valid_categories]
    if selected_categories:
        movies = movies.filter(category__in=selected_categories)

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    paginator = Paginator(movies, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Keep the search and filters in the pagination links
    params = request.GET.copy()
    params.pop("page", None)

    context = {
        "movies": page_obj,
        "page_obj": page_obj,
        "total_movies": paginator.count,
        "query_string": params.urlencode(),
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "search": search,
        "selected_categories": selected_categories,
        "selected_age_rating": age_rating,
    }
    return render(request, "movies/all_movies.html", context)


def movie_detail_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in or sign up to write a review.")
            return redirect_to_login(request.get_full_path())

        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            messages.success(request, f"Thanks! Your review of \"{movie.title}\" was posted.")
            return redirect("movies:movie_detail_view", movie_id=movie.id)
        messages.error(request, "Your review could not be posted. Please fix the errors below.")
    else:
        review_form = ReviewForm()

    cast = movie.cast.all().order_by("name")
    reviews = movie.reviews.select_related("user").order_by("-created_at")
    gallery = movie.gallery.all()
    stats = reviews.aggregate(average=Avg("score"), count=Count("id"))
    average_score = stats["average"]
    review_count = stats["count"]

    context = {
        "movie": movie,
        "cast": cast,
        "reviews": reviews,
        "gallery": gallery,
        "average_score": average_score,
        "review_count": review_count,
        "review_form": review_form,
    }
    return render(request, "movies/movie_detail.html", context)


@admin_required
def new_movie_view(request: HttpRequest):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f"\"{movie.title}\" was added successfully.")
            return redirect("movies:movie_detail_view", movie_id=movie.id)
        messages.error(request, "The movie could not be added. Please fix the errors below.")
    else:
        form = MovieForm()

    context = {
        "form": form,
        "title": "Add Movie",
        "button": "Add Movie",
    }
    return render(request, "movies/movie_form.html", context)


@admin_required
def update_movie_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, f"\"{movie.title}\" was updated successfully.")
            return redirect("movies:movie_detail_view", movie_id=movie.id)
        messages.error(request, "The movie could not be updated. Please fix the errors below.")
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


@admin_required
def delete_movie_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        title = movie.title
        movie.delete()
        messages.success(request, f"\"{title}\" was deleted.")
        return redirect("movies:all_movies_view")

    context = {
        "movie": movie,
    }
    return render(request, "movies/movie_delete.html", context)


@admin_required
def add_gallery_images_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        added = 0
        rejected = 0
        for uploaded_file in request.FILES.getlist("images"):
            image_form = MovieImageForm(files={"image": uploaded_file})
            if image_form.is_valid():
                movie_image = image_form.save(commit=False)
                movie_image.movie = movie
                movie_image.save()
                added += 1
            else:
                rejected += 1

        if added:
            messages.success(request, f"{added} image{'s' if added != 1 else ''} added to the gallery.")
        if rejected:
            messages.error(request, f"{rejected} file{'s' if rejected != 1 else ''} could not be uploaded. Please choose valid image files.")
        if not added and not rejected:
            messages.warning(request, "Please choose at least one image to upload.")

    return redirect("movies:update_movie_view", movie_id=movie.id)


@admin_required
def delete_gallery_image_view(request: HttpRequest, image_id: int):
    movie_image = get_object_or_404(MovieImage, id=image_id)
    movie_id = movie_image.movie.id

    if request.method == "POST":
        movie_image.image.delete(save=False)
        movie_image.delete()
        messages.success(request, "The image was removed from the gallery.")

    return redirect("movies:update_movie_view", movie_id=movie_id)

