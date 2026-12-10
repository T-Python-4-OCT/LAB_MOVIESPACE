from io import StringIO

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.management import CommandError, call_command
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from accounts.decorators import permission_needed

from . import favorites
from .forms import MovieForm, MovieImageForm, ReviewForm
from .models import Movie, MovieImage, Review

MOVIES_PER_PAGE = 6


def movie_list_view(request: HttpRequest) -> HttpResponse:
    query = request.GET.get("q", "").strip()
    categories = [value for value in request.GET.getlist("category") if value in Movie.Category.values]
    age_rating = request.GET.get("age_rating", "")

    movies = Movie.objects.annotate(avg_score=Avg("reviews__score"), review_count=Count("reviews")).order_by("-release_year", "title")

    if query:
        movies = movies.filter(title__icontains=query)
    if categories:
        any_category = Q()
        for category in categories:
            any_category |= Q(category=category)
        movies = movies.filter(any_category)
    if age_rating in Movie.AgeRating.values:
        movies = movies.filter(age_rating=age_rating)

    page_obj = Paginator(movies, MOVIES_PER_PAGE).get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "movies": page_obj.object_list,
        "query": query,
        "selected_categories": categories,
        "selected_age_rating": age_rating,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "is_filtered": bool(query or categories or age_rating),
    }
    return render(request, "movies/movie_list.html", context)


def movie_detail_view(request: HttpRequest, movie_id: int) -> HttpResponse:
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.info(request, _("Please sign up or log in to write a review."))
            return redirect_to_login(request.get_full_path())
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            messages.success(request, _("Thanks! Your review was posted."))
            return redirect("movies:movie_detail", movie_id=movie.id)
        messages.error(request, _("Your review could not be posted. Please fix the errors below."))
    else:
        review_form = ReviewForm()

    context = {
        "movie": movie,
        "cast": movie.cast.all(),
        "gallery": movie.gallery.all(),
        "reviews": movie.reviews.select_related("user__profile"),
        "avg_score": movie.reviews.aggregate(avg=Avg("score"))["avg"],
        "review_form": review_form,
    }
    return render(request, "movies/movie_detail.html", context)


@permission_needed("movies.add_movie", "movies:movie_list")
def movie_create_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, _("“%(title)s” was added. You can now add gallery images.") % {"title": movie.title})
            return redirect("movies:movie_update", movie_id=movie.id)
        messages.error(request, _("Please fix the errors below."))
    else:
        form = MovieForm()

    return render(request, "movies/movie_form.html", {"form": form, "is_edit": False})


@permission_needed("movies.change_movie", "movies:movie_list")
def movie_update_view(request: HttpRequest, movie_id: int) -> HttpResponse:
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        old_image = movie.featured_image.name
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            movie = form.save()
            if old_image and old_image != movie.featured_image.name:
                movie.featured_image.storage.delete(old_image)
            messages.success(request, _("“%(title)s” was updated.") % {"title": movie.title})
            return redirect("movies:movie_detail", movie_id=movie.id)
        messages.error(request, _("Please fix the errors below."))
    else:
        form = MovieForm(instance=movie)

    context = {
        "form": form,
        "movie": movie,
        "is_edit": True,
        "gallery": movie.gallery.all(),
        "image_form": MovieImageForm(),
    }
    return render(request, "movies/movie_form.html", context)


@permission_needed("movies.delete_movie", "movies:movie_list")
def movie_delete_view(request: HttpRequest, movie_id: int) -> HttpResponse:
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        title = movie.title
        files = [movie.featured_image] + [item.image for item in movie.gallery.all()]
        movie.delete()
        for file in files:
            if file:
                file.storage.delete(file.name)
        messages.success(request, _("“%(title)s” was deleted.") % {"title": title})
        return redirect("movies:movie_list")

    return render(request, "movies/movie_confirm_delete.html", {"movie": movie})


@permission_needed("movies.change_movie", "movies:movie_list")
@require_POST
def gallery_add_view(request: HttpRequest, movie_id: int) -> HttpResponse:
    movie = get_object_or_404(Movie, pk=movie_id)
    form = MovieImageForm(request.POST, request.FILES)

    if form.is_valid():
        image = form.save(commit=False)
        image.movie = movie
        image.save()
        messages.success(request, _("Gallery image added."))
    else:
        errors = " ".join(error for error_list in form.errors.values() for error in error_list)
        messages.error(request, _("The image could not be added. %(errors)s") % {"errors": errors})

    return redirect("movies:movie_update", movie_id=movie.id)


@permission_needed("movies.change_movie", "movies:movie_list")
@require_POST
def gallery_delete_view(request: HttpRequest, movie_id: int, image_id: int) -> HttpResponse:
    image = get_object_or_404(MovieImage, pk=image_id, movie_id=movie_id)
    image.image.delete(save=False)
    image.delete()
    messages.success(request, _("Gallery image removed."))
    return redirect("movies:movie_update", movie_id=movie_id)


@permission_needed("movies.change_movie", "movies:movie_list")
@require_POST
def imdb_refresh_view(request: HttpRequest) -> HttpResponse:
    try:
        call_command("update_imdb", stdout=StringIO())
    except CommandError as error:
        messages.error(request, _("Could not update the IMDb ratings. Check your internet connection and try again."))
    else:
        messages.success(request, _("IMDb ratings are up to date."))
    return redirect("movies:movie_list")


def favorites_view(request: HttpRequest) -> HttpResponse:
    ids = favorites.get_ids(request)
    found = {
        movie.id: movie
        for movie in Movie.objects.filter(id__in=ids).annotate(avg_score=Avg("reviews__score"), review_count=Count("reviews"))
    }
    movies = [found[movie_id] for movie_id in ids if movie_id in found]
    if len(movies) != len(ids):
        favorites.save_ids(request, [movie.id for movie in movies])
    return render(request, "movies/favorites.html", {"movies": movies})


@require_POST
def favorite_toggle_view(request: HttpRequest, movie_id: int) -> HttpResponse:
    movie = get_object_or_404(Movie, pk=movie_id)
    if favorites.toggle(request, movie.id):
        messages.success(request, _("“%(title)s” was added to your favorites.") % {"title": movie.title})
    else:
        messages.success(request, _("“%(title)s” was removed from your favorites.") % {"title": movie.title})

    next_url = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return redirect(next_url)
    return redirect("movies:movie_detail", movie_id=movie.id)


@permission_needed("movies.delete_review", "movies:movie_list")
@require_POST
def review_delete_view(request: HttpRequest, movie_id: int, review_id: int) -> HttpResponse:
    review = get_object_or_404(Review, pk=review_id, movie_id=movie_id)
    author = review.user.username if review.user else _("Guest")
    review.delete()
    messages.success(request, _("The review by %(name)s was deleted.") % {"name": author})
    return redirect(f"{reverse('movies:movie_detail', args=[movie_id])}#reviews")
