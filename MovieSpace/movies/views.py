from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Avg, F
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.decorators import staff_required
from accounts.models import Bookmark

from .forms import EditMovieForm, MovieForm, ReviewForm
from .models import Movie, MovieCategory, MovieImage, Review


def movie_list(request):
    movies = Movie.objects.prefetch_related("movie_categories").annotate(
        average_review_score=Avg("reviews__score")
    )
    query = request.GET.get("q", "").strip()
    selected_categories = request.GET.getlist("category")
    age_rating = request.GET.get("age_rating", "")
    sort_order = request.GET.get("sort", "newest")
    sortings = {
        "newest": ("-release_year", "title"),
        "oldest": ("release_year", "title"),
        "rating_high": (F("rating").desc(nulls_last=True), "-release_year", "title"),
        "rating_low": (F("rating").asc(nulls_last=True), "-release_year", "title"),
    }
    if sort_order not in sortings:
        sort_order = "newest"

    if query:
        movies = movies.filter(title__icontains=query)
    selected_categories = [
        category
        for category in selected_categories
        if category in Movie.Category.values
    ]
    if selected_categories:
        matching_movie_ids = MovieCategory.objects.filter(
            category__in=selected_categories
        ).values("movie_id")
        movies = movies.filter(pk__in=matching_movie_ids)
    if age_rating in Movie.AgeRating.values:
        movies = movies.filter(age_rating=age_rating)
    else:
        age_rating = ""
    movies = movies.order_by(*sortings[sort_order])
    page_obj = Paginator(movies, 6).get_page(request.GET.get("page"))

    return render(
        request,
        "movies/movie_list.html",
        {
            "movies": page_obj.object_list,
            "page_obj": page_obj,
            "page_range": page_obj.paginator.get_elided_page_range(
                page_obj.number, on_each_side=1, on_ends=1
            ),
            "query": query,
            "selected_categories": selected_categories,
            "selected_age_rating": age_rating,
            "selected_sort": sort_order,
            "sort_options": (
                ("newest", "Newest"),
                ("oldest", "Oldest"),
                ("rating_high", "Highest rated"),
                ("rating_low", "Lowest rated"),
            ),
            "categories": Movie.Category.choices,
            "age_ratings": Movie.AgeRating.choices,
        },
    )


def movie_detail(request, pk):
    movie = get_object_or_404(
        Movie.objects.prefetch_related("cast", "gallery", "movie_categories").annotate(
            average_review_score=Avg("reviews__score")
        ),
        pk=pk,
    )
    is_bookmarked = request.user.is_authenticated and Bookmark.objects.filter(
        user=request.user, movie=movie
    ).exists()
    review_form = ReviewForm(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect_to_login(
                request.get_full_path(), login_url=reverse("login")
            )
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.author = request.user
            review.save()
            messages.success(request, f"Your review for “{movie.title}” was added.")
            return redirect("movie_detail", pk=movie.pk)
    return render(
        request,
        "movies/movie_detail.html",
        {
            "movie": movie,
            "is_bookmarked": is_bookmarked,
            "reviews": movie.reviews.select_related("author").all(),
            "review_form": review_form,
        },
    )


@staff_required
def movie_create(request):
    form = MovieForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
    )
    if request.method == "POST" and form.is_valid():
        movie = form.save()
        messages.success(request, f"“{movie.title}” was added to the collection.")
        return redirect("movie_detail", pk=movie.pk)
    return render(
        request,
        "movies/movie_form.html",
        {"form": form, "page_title": "Add a movie", "submit_label": "Create movie"},
    )


@staff_required
def movie_update(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    form = EditMovieForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
        instance=movie,
    )
    if request.method == "POST" and form.is_valid():
        movie = form.save()
        gallery_images = form.cleaned_data["gallery_images"]
        for image in gallery_images:
            MovieImage.objects.create(movie=movie, image=image)
        if gallery_images:
            messages.success(request, "Movie details and gallery images were saved.")
            return redirect("movie_update", pk=movie.pk)
        messages.success(request, f"Changes to “{movie.title}” were saved.")
        return redirect("movie_detail", pk=movie.pk)
    return render(
        request,
        "movies/movie_form.html",
        {
            "form": form,
            "movie": movie,
            "page_title": "Edit movie",
            "submit_label": "Save changes",
        },
    )


@staff_required
def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        title = movie.title
        movie.delete()
        messages.success(request, f"“{title}” was deleted.")
        return redirect("movie_list")
    return render(
        request,
        "movies/confirm_delete.html",
        {
            "item": movie,
            "item_type": "movie",
            "cancel_url": "movie_detail",
            "cancel_pk": movie.pk,
        },
    )


@require_POST
@staff_required
def review_delete(request, review_pk):
    review = get_object_or_404(Review.objects.select_related("movie"), pk=review_pk)
    movie = review.movie
    review.delete()
    messages.success(request, "Review was deleted.")
    return redirect("movie_detail", pk=movie.pk)


@require_POST
@staff_required
def gallery_image_delete(request, movie_pk, image_pk):
    movie = get_object_or_404(Movie, pk=movie_pk)
    image = get_object_or_404(MovieImage, pk=image_pk, movie=movie)
    image.image.delete(save=False)
    image.delete()
    messages.success(request, "Gallery image was removed.")
    return HttpResponseRedirect(reverse("movie_update", args=[movie.pk]))
