from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.utils.http import url_has_allowed_host_and_scheme
from .models import Movie, MovieImage, Review
from .forms import MovieForm, ReviewForm, GalleryUploadForm

MOVIES_PER_PAGE = 4


def deny_without_perm(request: HttpRequest, perm: str, message: str):
    if not request.user.is_authenticated:
        messages.error(request, "Log in to continue.")
        return redirect_to_login(request.get_full_path())

    if not request.user.has_perm(perm):
        messages.error(request, message)
        return redirect("movies:all_movies")

    return None


def all_movies(request: HttpRequest):
    q = request.GET.get("q", "").strip()
    age_rating = request.GET.get("age_rating", "")

    selected_categories = [
        value for value in request.GET.getlist("category")
        if value in Movie.Category.values
    ]

    movies = Movie.objects.annotate(
        avg_score=Avg("reviews__score"),
        review_count=Count("reviews"),
    )

    if q:
        movies = movies.filter(title__icontains=q)

    if selected_categories:
        category_filter = Q()
        for value in selected_categories:
            category_filter |= Q(category=value)
        movies = movies.filter(category_filter)

    if age_rating in Movie.AgeRating.values:
        movies = movies.filter(age_rating=age_rating)
    else:
        age_rating = ""

    movies = movies.order_by("-release_year", "title")

    paginator = Paginator(movies, MOVIES_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "movies/all_movies.html", {
        "page_obj": page_obj,
        "query_string": params.urlencode(),
        "q": q,
        "selected_categories": selected_categories,
        "age_rating": age_rating,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "is_filtered": bool(q or selected_categories or age_rating),
    })


def movie_detail(request: HttpRequest, movie_id: int):
    movie = Movie.objects.filter(id=movie_id).first()
    if movie is None:
        messages.error(request, "That movie doesn't exist.")
        return redirect("movies:all_movies")

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Log in to write a review.")
            return redirect_to_login(request.get_full_path())

        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            messages.success(request, "Your review was posted.")
            return redirect("movies:movie_detail", movie_id=movie.id)
        messages.error(request, "Your review needs a score and some text.")
    else:
        review_form = ReviewForm()

    reviews = movie.reviews.select_related("user__profile").order_by("-created_at")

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
    denied = deny_without_perm(request, "movies.add_movie", "You don't have permission to add movies.")
    if denied:
        return denied

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f'"{movie.title}" was added.')
            return redirect("movies:movie_detail", movie_id=movie.id)
        messages.error(request, "The movie wasn't saved. Check the fields below.")
    else:
        form = MovieForm()

    return render(request, "movies/movie_form.html", {
        "form": form,
        "is_edit": False,
    })


def update_movie(request: HttpRequest, movie_id: int):
    denied = deny_without_perm(request, "movies.change_movie", "You don't have permission to edit movies.")
    if denied:
        return denied

    movie = Movie.objects.filter(id=movie_id).first()
    if movie is None:
        messages.error(request, "That movie doesn't exist.")
        return redirect("movies:all_movies")

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{movie.title}" was updated.')
            return redirect("movies:movie_detail", movie_id=movie.id)
        messages.error(request, "Your changes weren't saved. Check the fields below.")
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
    denied = deny_without_perm(request, "movies.change_movie", "You don't have permission to edit movies.")
    if denied:
        return denied

    movie = Movie.objects.filter(id=movie_id).first()
    if movie is None:
        messages.error(request, "That movie doesn't exist.")
        return redirect("movies:all_movies")

    if request.method != "POST":
        return redirect("movies:update_movie", movie_id=movie.id)

    gallery_form = GalleryUploadForm(request.POST, request.FILES)
    if gallery_form.is_valid():
        images = gallery_form.cleaned_data["images"]
        for image in images:
            MovieImage.objects.create(movie=movie, image=image)
        messages.success(request, f"{len(images)} image{'s' if len(images) > 1 else ''} added to the gallery.")
        return redirect("movies:update_movie", movie_id=movie.id)

    messages.error(request, "The images weren't uploaded. Pick at least one valid image.")
    return render(request, "movies/movie_form.html", {
        "form": MovieForm(instance=movie),
        "movie": movie,
        "is_edit": True,
        "gallery": movie.gallery.all(),
        "gallery_form": gallery_form,
    })


def delete_gallery_image(request: HttpRequest, movie_id: int, image_id: int):
    denied = deny_without_perm(request, "movies.change_movie", "You don't have permission to edit movies.")
    if denied:
        return denied

    if request.method == "POST":
        gallery_image = MovieImage.objects.filter(id=image_id, movie_id=movie_id).first()
        if gallery_image is not None:
            gallery_image.image.delete(save=False)
            gallery_image.delete()
            messages.success(request, "Image removed from the gallery.")

    return redirect("movies:update_movie", movie_id=movie_id)


def delete_movie(request: HttpRequest, movie_id: int):
    denied = deny_without_perm(request, "movies.delete_movie", "You don't have permission to delete movies.")
    if denied:
        return denied

    movie = Movie.objects.filter(id=movie_id).first()
    if movie is None:
        messages.error(request, "That movie doesn't exist.")
        return redirect("movies:all_movies")

    if request.method == "POST":
        title = movie.title
        movie.delete()
        messages.success(request, f'"{title}" was deleted.')
        return redirect("movies:all_movies")

    return render(request, "movies/movie_confirm_delete.html", {
        "movie": movie,
    })


def delete_review(request: HttpRequest, movie_id: int, review_id: int):
    denied = deny_without_perm(request, "movies.delete_review", "You don't have permission to delete reviews.")
    if denied:
        return denied

    if request.method == "POST":
        review = Review.objects.filter(id=review_id, movie_id=movie_id).first()
        if review is not None:
            review.delete()
            messages.success(request, "The review was deleted.")

    next_url = request.POST.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect("movies:movie_detail", movie_id=movie_id)