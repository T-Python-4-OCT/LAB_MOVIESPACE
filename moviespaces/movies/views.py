"""Views of the movies app: all movies (search + filters), details (+ reviews), add, edit (+ gallery), delete."""

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from actors.models import Actor
from movies.forms import GalleryForm, MovieFilterForm, MovieForm, ReviewForm
from movies.models import GALLERY_MAX_IMAGES, Movie, MovieImage
from movies.queries import actors_with_scores, movies_with_scores, reviews_with_movie_scores


def cast_with_counts(movie: Movie):
    """Whole-site film and review statistics for each cast member."""
    return actors_with_scores().filter(id__in=movie.cast.values("id"))


def delete_movie_files(movie: Movie) -> None:
    """Delete the movie's images from the media folder (the database rows are deleted by CASCADE)."""
    for picture in movie.gallery.all():
        picture.image.delete(save=False)
    movie.featured_image.delete(save=False)


def all_movies(request: HttpRequest) -> HttpResponse:
    """/movies/?q=night&category=horror&age_rating=16%2B -> the search and the filters work alone or together."""
    form = MovieFilterForm(request.GET)
    movies = movies_with_scores()
    searched = False
    filter_labels = []          # e.g. ["Horror", "16+"] to show what was chosen

    if form.is_valid():
        q = form.cleaned_data["q"].strip()
        category = form.cleaned_data["category"]
        age_rating = form.cleaned_data["age_rating"]
        if q:
            movies = movies.filter(title__icontains=q)        # part of the title, any capital letters
        if category:
            movies = movies.filter(category__in=category)
            filter_labels.extend(Movie.Category(value).label for value in category)
        if age_rating:
            movies = movies.filter(age_rating=age_rating)
            filter_labels.append(Movie.AgeRating(age_rating).label)
        searched = bool(q or category or age_rating)

    page_obj = Paginator(movies, 6).get_page(request.GET.get("page"))
    # Keep search and every selected category (including repeated GET keys)
    # across Previous / Next page links, without a stale page number.
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "movies/all_movies.html", {
        "form": form, "movies": page_obj.object_list, "page_obj": page_obj,
        "total_results": page_obj.paginator.count, "query_string": query.urlencode(),
        "searched": searched, "filter_labels": filter_labels,
    })


def movie_detail(request: HttpRequest, movie_id: int) -> HttpResponse:
    movie = get_object_or_404(movies_with_scores(), id=movie_id)

    # The review form is sent to this same page (POST)
    review_form = ReviewForm(request.POST or None)
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), "accounts:login")
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            messages.success(request, "Thank you! Your review was posted.")
            return redirect(reverse("movies:detail", args=[movie.id]) + "#reviews")
        messages.error(request, "Review not saved. Please correct the highlighted fields.")

    # Movies you might also like: the same category first, then the newest others
    same = list(movies_with_scores().filter(category=movie.category).exclude(id=movie.id)[:4])
    others = movies_with_scores().exclude(id__in=[movie.id] + [m.id for m in same])[: 4 - len(same)]

    return render(request, "movies/movie_detail.html", {
        "movie": movie,
        "cast": cast_with_counts(movie),
        "gallery": movie.gallery.all(),
        "reviews": reviews_with_movie_scores().filter(movie=movie).select_related("user"),
        "review_form": review_form,
        "is_favorite": (request.user.is_authenticated and movie.favorited_by_profiles.filter(user=request.user).exists()),
        "is_bookmarked": (request.user.is_authenticated and movie.bookmarked_by_profiles.filter(user=request.user).exists()),
        "more_movies": same + list(others),
    })


@login_required
@permission_required("movies.add_movie", raise_exception=True)
def add_movie(request: HttpRequest) -> HttpResponse:
    # request.FILES has the uploaded image (the <form> needs enctype="multipart/form-data")
    form = MovieForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        movie = form.save()             # also saves the cast (ManyToMany)
        messages.success(request, f"“{movie.title}” was added. You can add gallery images from Edit Movie.")
        return redirect("movies:detail", movie_id=movie.id)
    return render(request, "movies/movie_form.html", {"form": form})


@login_required
@permission_required("movies.change_movie", raise_exception=True)
def edit_movie(request: HttpRequest, movie_id: int) -> HttpResponse:
    movie = get_object_or_404(Movie, id=movie_id)
    old_image = movie.featured_image.name
    form = MovieForm(request.POST or None, request.FILES or None, instance=movie)
    if request.method == "POST" and form.is_valid():
        movie = form.save()
        if "featured_image" in form.changed_data and old_image:
            movie.featured_image.storage.delete(old_image)        # the old image is replaced
        messages.success(request, f"“{movie.title}” was updated.")
        return redirect("movies:detail", movie_id=movie.id)
    return render_edit_page(request, movie, form, GalleryForm(movie=movie))


def render_edit_page(request, movie, form, gallery_form):
    return render(request, "movies/movie_form.html", {
        "form": form,
        "movie": movie,
        "gallery": movie.gallery.all(),
        "gallery_form": gallery_form,
        "gallery_max": GALLERY_MAX_IMAGES,
    })


@login_required
@permission_required("movies.change_movie", raise_exception=True)
@require_POST
def add_gallery_images(request: HttpRequest, movie_id: int) -> HttpResponse:
    movie = get_object_or_404(Movie, id=movie_id)
    gallery_form = GalleryForm(request.POST, request.FILES, movie=movie)
    if gallery_form.is_valid():
        for image in gallery_form.cleaned_data["images"]:
            MovieImage.objects.create(movie=movie, image=image)
        count = len(gallery_form.cleaned_data["images"])
        messages.success(request, f"{count} image{'s' if count > 1 else ''} added to the gallery.")
        return redirect(reverse("movies:edit", args=[movie.id]) + "#gallery")
    # Show the Edit page again with the gallery error
    return render_edit_page(request, movie, MovieForm(instance=movie), gallery_form)


@login_required
@permission_required("movies.change_movie", raise_exception=True)
@require_POST
def remove_gallery_image(request: HttpRequest, image_id: int) -> HttpResponse:
    picture = get_object_or_404(MovieImage, id=image_id)
    movie_id = picture.movie_id
    picture.image.delete(save=False)
    picture.delete()
    messages.success(request, "The image was removed from the gallery.")
    return redirect(reverse("movies:edit", args=[movie_id]) + "#gallery")


@login_required
@permission_required("movies.delete_movie", raise_exception=True)
def delete_movie(request: HttpRequest, movie_id: int) -> HttpResponse:
    """GET: the confirmation page.  POST: delete the movie (its reviews and gallery go with it: CASCADE)."""
    movie = get_object_or_404(Movie, id=movie_id)
    if request.method == "POST":
        title = movie.title
        delete_movie_files(movie)
        movie.delete()
        messages.success(request, f"“{title}” was deleted.")
        return redirect("movies:all")
    return render(request, "movies/movie_delete.html", {"movie": movie})


@login_required
@permission_required("movies.delete_review", raise_exception=True)
@require_POST
def delete_review(request: HttpRequest, review_id: int) -> HttpResponse:
    """Delete a review only when the user has the delete_review permission.

    Permissions can be assigned to a user or through an Auth Group in Django Admin.
    No movie-editing permission is needed.
    """
    from movies.models import Review

    review = get_object_or_404(Review, pk=review_id)
    movie_id = review.movie_id
    review.delete()
    messages.success(request, "The review was deleted.")
    return redirect(reverse("movies:detail", args=[movie_id]) + "#reviews")
