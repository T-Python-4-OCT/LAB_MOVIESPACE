# Handle movie listings and submissions.
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Count, F, Q
from .forms import MovieForm, MovieImageForm
from django.core.paginator import Paginator
from reviews.forms import ReviewForm
from .models import Movie, MovieImage



def all_movies(request):
    search_query = request.GET.get("q", "").strip()
    selected_categories = [
        category
        for category in request.GET.getlist("category")
        if category in Movie.Category.values
    ]
    selected_age_rating = request.GET.get("age_rating", "")
    selected_sort_by = request.GET.get("sort_by", "title")

    movies = Movie.objects.all()

    if search_query:
        movies = movies.filter(title__icontains=search_query)

    if selected_categories:
        movies = movies.filter(category__in=selected_categories)

    if selected_age_rating in Movie.AgeRating.values:
        movies = movies.filter(age_rating=selected_age_rating)

    movies = movies.annotate(average_score=Avg("reviews__score"))

    if selected_sort_by == "highest":
        movies = movies.annotate(
            five_star_reviews=Count("reviews", filter=Q(reviews__score=5)),
        ).order_by(
            F("average_score").desc(nulls_last=True),
            "-five_star_reviews",
            "title",
        )
    elif selected_sort_by == "lowest":
        movies = movies.annotate(
            one_star_reviews=Count("reviews", filter=Q(reviews__score=1)),
        ).order_by(
            F("average_score").asc(nulls_last=True),
            "-one_star_reviews",
            "title",
        )
    else:
        selected_sort_by = "all"
        movies = movies.order_by("title")


    paginator = Paginator(movies, 5)
    page_obj = paginator.get_page(request.GET.get("page"))
    query_params = request.GET.copy()
    query_params.pop("page", None)
    context = {
        "movies": page_obj,
        "page_obj": page_obj,
        "search_query": search_query,
        "selected_categories": selected_categories,
        "selected_age_rating": selected_age_rating,
        "selected_sort_by": selected_sort_by,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "querystring": query_params.urlencode(),
    }

    return render(request, "movies/all_movies.html", context)

@login_required(login_url="accounts:signin")
def movie_create(request):
    if not request.user.has_perm("movies.add_movie"):
        raise PermissionDenied

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Movie added successfully")
            return redirect("all_movies")
    else:
        form = MovieForm()

    return render(request, "movies/movie_form.html", {"form": form})


@login_required(login_url="accounts:signin")
def movie_edit(request, movie_id):
    if not request.user.has_perm("movies.change_movie"):
        raise PermissionDenied

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        action = request.POST.get("action", "update_movie")

        if action == "add_gallery":
            image_files = request.FILES.getlist("gallery_images")
            image_forms = [
                MovieImageForm(files={"image": image_file})
                for image_file in image_files
            ]
            valid_forms = [image_form.is_valid() for image_form in image_forms]
            gallery_errors = []

            if not image_files:
                gallery_errors.append("Choose at least one image.")

            for image_form in image_forms:
                gallery_errors.extend(image_form.errors.get("image", []))

            if image_files and all(valid_forms):
                for image_form in image_forms:
                    gallery_image = image_form.save(commit=False)
                    gallery_image.movie = movie
                    gallery_image.save()
                messages.success(request, "Gallery images added successfully")
                return redirect("movie_edit", movie_id=movie.id)

            return render(
                request,
                "movies/movie_form.html",
                {
                    "form": MovieForm(instance=movie),
                    "movie": movie,
                    "gallery_images": movie.gallery.all(),
                    "gallery_errors": gallery_errors,
                },
            )

        if action == "delete_gallery":
            gallery_image = get_object_or_404(
                MovieImage,
                pk=request.POST.get("image_id"),
                movie=movie,
            )
            gallery_image.image.delete(save=False)
            gallery_image.delete()
            messages.success(request, "Gallery image removed successfully", extra_tags="deleted")
            return redirect("movie_edit", movie_id=movie.id)

        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, "Movie updated successfully")
            return redirect("all_movies")
    else:
        form = MovieForm(instance=movie)

    return render(
        request,
        "movies/movie_form.html",
        {
            "form": form,
            "movie": movie,
            "gallery_images": movie.gallery.all(),
        },
    )


def movie_detail(request, movie_id):
    movie = get_object_or_404(
        Movie.objects.prefetch_related("cast", "gallery", "reviews__user__profile"),
        pk=movie_id,
    )

    average_score = movie.reviews.aggregate(
        average_score=Avg("score")
    )["average_score"]

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("accounts:signin")

        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            messages.success(request, "Review added successfully.")
            return redirect("movie_detail", movie_id=movie.id)
    else:
        form = ReviewForm()

    return render(
        request,
        "movies/movie_detail.html",
        {
            "movie": movie,
            "review_form": form,
            "average_score": average_score,
        },
    )
@login_required(login_url="accounts:signin")
def movie_delete(request, movie_id):
    if not request.user.has_perm("movies.delete_movie"):
        raise PermissionDenied

    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        if movie.featured_image:
            movie.featured_image.delete(save=False)

        for gallery_image in movie.gallery.all():
            gallery_image.image.delete(save=False)

        movie.delete()
        messages.success(request, "Movie deleted successfully", extra_tags="deleted")
        return redirect("all_movies")

    return render(
        request,
        "movies/movie_confirm_delete.html",
        {"movie": movie},
    )
