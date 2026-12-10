from profiles.models import Bookmark

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Count
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST

from .forms import MovieForm, MovieImageForm, ReviewForm
from .models import Movie, MovieImage, Review
from users.decorators import admin_required


def movie_list(request):
    query = request.GET.get("q", "").strip()
    selected_categories = request.GET.getlist("category")
    age_rating = request.GET.get("age_rating", "")

    valid_categories = dict(
        Movie._meta.get_field("category").flatchoices
    )
    valid_age_ratings = dict(
        Movie._meta.get_field("age_rating").flatchoices
    )

    selected_categories = [
        item for item in selected_categories
        if item in valid_categories
    ]

    movies = Movie.objects.all()

    if query:
        movies = movies.filter(title__icontains=query)

    if selected_categories:
        movies = movies.filter(category__in=selected_categories)

    if age_rating in valid_age_ratings:
        movies = movies.filter(age_rating=age_rating)

    movies = movies.annotate(
        average_rating=Avg("reviews__score")
    ).order_by("-release_year", "-id")

    paginator = Paginator(movies, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    page_params = request.GET.copy()
    page_params.pop("page", None)

    context = {
        "movies": page_obj,
        "page_obj": page_obj,
        "query": query,
        "selected_category": (
            selected_categories[0] if selected_categories else ""
        ),
        "selected_categories": selected_categories,
        "selected_age_rating": age_rating,
        "categories": Movie._meta.get_field("category").choices,
        "age_ratings": Movie._meta.get_field("age_rating").choices,
        "page_query": page_params.urlencode(),
    }

    return render(request, "movies/movie_list.html", context)


def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    rating_stats = Review.objects.filter(movie=movie).aggregate(
        average_rating=Avg("score"),
        reviews_count=Count("id"),
    )

    context = {
        "movie": movie,
        "is_bookmarked": (
            Bookmark.objects.filter(user=request.user, movie=movie).exists()
            if request.user.is_authenticated else False
        ),
        "cast": movie.cast.all(),
        "gallery": movie.gallery.all(),
        "reviews": movie.reviews.select_related("user").order_by(
            "-created_at", "-id"
        ),
        "review_form": ReviewForm(),
        "average_rating": rating_stats["average_rating"],
        "reviews_count": rating_stats["reviews_count"],
    }

    return render(request, "movies/movie_detail.html", context)


@login_required(login_url="users:login")
@require_POST
def review_create(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    form = ReviewForm(request.POST)

    if form.is_valid():
        review = form.save(commit=False)
        review.movie = movie
        review.user = request.user
        review.save()

        messages.success(request, "Review submitted successfully.")
        return redirect("movies:detail", movie_id=movie.id)

    messages.error(request, "Please provide a valid rating and review.")
    return redirect("movies:detail", movie_id=movie.id)


@admin_required
def movie_create(request):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)

        if form.is_valid():
            movie = form.save()
            messages.success(request, "Movie added successfully.")
            return redirect("movies:detail", movie_id=movie.id)
    else:
        form = MovieForm()

    return render(
        request,
        "movies/movie_form.html",
        {"form": form, "is_edit": False}
    )


@admin_required
def movie_update(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        form = MovieForm(
            request.POST,
            request.FILES,
            instance=movie
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Movie updated successfully.")
            return redirect("movies:detail", movie_id=movie.id)
    else:
        form = MovieForm(instance=movie)

    return render(
        request,
        "movies/movie_form.html",
        {
            "form": form,
            "movie": movie,
            "is_edit": True,
            "gallery": movie.gallery.all(),
            "image_form": MovieImageForm(),
        }
    )


@admin_required
def movie_delete(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        movie.delete()
        messages.success(request, "Movie deleted successfully.")
        return redirect("movies:list")

    return render(
        request,
        "movies/movie_confirm_delete.html",
        {"movie": movie}
    )


@admin_required
@require_POST
def movie_image_add(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    form = MovieImageForm(request.POST, request.FILES)

    if form.is_valid():
        movie_image = form.save(commit=False)
        movie_image.movie = movie
        movie_image.save()

        messages.success(
            request,
            "Gallery image added successfully."
        )

    return redirect("movies:update", movie_id=movie.id)


@admin_required
@require_POST
def movie_image_delete(request, movie_id, image_id):
    movie = get_object_or_404(Movie, id=movie_id)

    movie_image = get_object_or_404(
        MovieImage,
        id=image_id,
        movie=movie
    )

    movie_image.delete()

    messages.success(
        request,
        "Gallery image deleted successfully."
    )

    return redirect("movies:update", movie_id=movie.id)
