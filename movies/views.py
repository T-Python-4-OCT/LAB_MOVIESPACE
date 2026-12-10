"""Movies app — function-based views only."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, F, Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.permissions import deny
from reviews.forms import ReviewForm

from .forms import GalleryUploadForm, MovieForm
from .models import Movie, MovieImage


def movies_with_ratings():
    """Every movie with its average score and number of reviews (ORM aggregation)."""
    return Movie.objects.annotate(avg_score=Avg("reviews__score"), review_count=Count("reviews", distinct=True))


MOVIES_PER_PAGE = 6

SORTS = {  # ?sort=  ->  (label, ordering)
    "year": ("Release year", ["-release_year", "title"]),
    "rating": ("H&HMDb rating", [F("avg_score").desc(nulls_last=True), "-review_count", "title"]),
    "reviews": ("Number of reviews", ["-review_count", "title"]),
    "title": ("Alphabetical", ["title"]),
}


def cast_in_billing_order():
    """Prefetch each movie's cast in the order the actors were added (main stars first), not A–Z."""
    from actors.models import Actor
    return Prefetch("cast", queryset=Actor.objects.order_by("pk"))


def movie_list(request):
    """All Movies: title search + one or more categories + age rating filters, a sort order and pagination (GET).

    ?category=horror&category=action  ->  horror OR action movies.
    ?page=2                           ->  the next 6 movies (the filters stay in the URL).
    """
    q = request.GET.get("q", "").strip()
    # getlist: the category checkboxes can send the same key many times; unknown values are ignored
    selected_categories = [c for c in request.GET.getlist("category") if c in Movie.Category.values]
    age_rating = request.GET.get("age_rating", "")
    sort = request.GET.get("sort", "year")
    if sort not in SORTS:
        sort = "year"

    movies = movies_with_ratings()
    if q:
        movies = movies.filter(title__icontains=q)
    if selected_categories:
        movies = movies.filter(category__in=selected_categories)  # horror OR action OR ...
    if age_rating in Movie.AgeRating.values:
        movies = movies.filter(age_rating=age_rating)
    else:
        age_rating = ""

    movies = movies.select_related("director").prefetch_related(cast_in_billing_order()).order_by(*SORTS[sort][1])
    page_obj = Paginator(movies, MOVIES_PER_PAGE).get_page(request.GET.get("page"))  # bad/too-big page -> a valid one

    return render(request, "movies/movie_list.html", {
        "movies": page_obj,          # only the 6 movies of this page
        "page_obj": page_obj,
        "sort": sort,
        "sorts": [(key, label) for key, (label, _) in SORTS.items()],
        "q": q,
        "selected_categories": selected_categories,
        "age_rating": age_rating,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "is_filtered": bool(q or selected_categories or age_rating),
        "total": Movie.objects.count(),
    })


def movie_detail_context(movie, user=None):
    """Everything the movie page shows (also used by reviews.add_review when a review is invalid)."""
    rating = movie.reviews.aggregate(average=Avg("score"), count=Count("id"))
    more_by_director = []
    if movie.director_id:
        more_by_director = movies_with_ratings().filter(director_id=movie.director_id).exclude(pk=movie.pk)
    return {
        "movie": movie,
        "cast": movie.cast.annotate(movie_count=Count("movies")).order_by("pk"),
        "gallery": movie.images.all(),
        "reviews": movie.reviews.select_related("user"),
        "rating": rating,
        "review_form": ReviewForm() if user is not None and user.is_authenticated else None,
        "more_movies": movies_with_ratings().filter(category=movie.category).exclude(pk=movie.pk)[:12],
        "more_by_director": more_by_director,
    }


def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie.objects.select_related("director"), pk=movie_id)
    return render(request, "movies/movie_detail.html", movie_detail_context(movie, request.user))


def movie_create(request):
    # Add Permission: users without "movies.add_movie" are refused (login page or 403)
    if not request.user.has_perm("movies.add_movie"):
        return deny(request)
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)  # request.FILES carries the poster
        if form.is_valid():
            movie = form.save()  # saves the cast (ManyToMany) too
            messages.success(request, f"“{movie.title}” was added. You can now add gallery images.")
            return redirect("movies:movie_edit", movie_id=movie.pk)
        messages.error(request, "The movie wasn't saved. Please fix the errors below.")
    else:
        form = MovieForm()
    return render(request, "movies/movie_form.html", {"form": form, "is_edit": False})


def movie_edit(request, movie_id):
    """Edit all movie information. The gallery (upload / remove) lives on the same page."""
    # Change Permission: users without "movies.change_movie" are refused (login page or 403)
    if not request.user.has_perm("movies.change_movie"):
        return deny(request)
    movie = get_object_or_404(Movie, pk=movie_id)
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, f"“{movie.title}” was updated.")
            return redirect(movie)
        messages.error(request, "The changes weren't saved. Please fix the errors below.")
    else:
        form = MovieForm(instance=movie)
    return render(request, "movies/movie_form.html", {
        "form": form, "movie": movie, "is_edit": True,
        "gallery_form": GalleryUploadForm(), "gallery": movie.images.all(),
    })


@require_POST
def gallery_upload(request, movie_id):
    """Upload one or more gallery images for an existing movie."""
    # Change Permission (the gallery is part of editing a movie): users without "movies.change_movie" are refused (login page or 403)
    if not request.user.has_perm("movies.change_movie"):
        return deny(request)
    movie = get_object_or_404(Movie, pk=movie_id)
    form = GalleryUploadForm(request.POST, request.FILES)
    if form.is_valid():
        images = form.cleaned_data["images"]
        for img in images:
            MovieImage.objects.create(movie=movie, image=img)
        messages.success(request, f"{len(images)} image{'s' if len(images) != 1 else ''} added to the gallery.")
        return redirect("movies:movie_edit", movie_id=movie.pk)
    messages.error(request, "The images weren't uploaded. Please fix the errors below.")
    return render(request, "movies/movie_form.html", {
        "form": MovieForm(instance=movie), "movie": movie, "is_edit": True,
        "gallery_form": form, "gallery": movie.images.all(),
    }, status=400)


@require_POST
def gallery_image_delete(request, image_id):
    """Remove one gallery image (POST only)."""
    # Change Permission (removing a gallery photo edits the movie, it does not delete it): users without "movies.change_movie" are refused (login page or 403)
    if not request.user.has_perm("movies.change_movie"):
        return deny(request)
    image = get_object_or_404(MovieImage.objects.select_related("movie"), pk=image_id)
    movie = image.movie
    image.delete()
    messages.success(request, "The image was removed from the gallery.")
    return redirect("movies:movie_edit", movie_id=movie.pk)


def movie_delete(request, movie_id):
    """GET shows the confirmation page; only POST deletes."""
    # Delete Permission (GET and POST): users without "movies.delete_movie" are refused (login page or 403)
    if not request.user.has_perm("movies.delete_movie"):
        return deny(request)
    movie = get_object_or_404(Movie, pk=movie_id)
    if request.method == "POST":
        title = movie.title
        movie.delete()
        messages.success(request, f"“{title}” was deleted.")
        return redirect("movies:movie_list")
    return render(request, "movies/movie_confirm_delete.html", {"movie": movie})
