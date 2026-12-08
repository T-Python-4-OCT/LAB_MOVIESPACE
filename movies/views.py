from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, F
from django.http import HttpRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from .forms import MovieForm, MovieImageForm, ReviewForm
from actors.models import Actor

from .models import Casting, Movie, MovieImage

MOVIES_PER_PAGE = 6

# value -> (label, ordering)
SORT_OPTIONS = {
    "newest": (_("Newest first"), ["-release_year", "title"]),
    "oldest": (_("Oldest first"), ["release_year", "title"]),
    "rating": (_("Highest rated"), [F("avg_score").desc(nulls_last=True), "-reviews_count", "title"]),
    "reviews": (_("Most reviewed"), ["-reviews_count", "title"]),
    "likes": (_("Most liked"), ["-likes", "title"]),
    "title": (_("Title (A–Z)"), ["title"]),
}


def with_ratings(queryset):
    return queryset.annotate(avg_score=Avg("reviews__score"), reviews_count=Count("reviews", distinct=True))


def all_movies_view(request: HttpRequest):
    movies = with_ratings(Movie.objects.all())

    # Title search (partial, case-insensitive)
    search = request.GET.get("search", "").strip()
    if search:
        movies = movies.filter(title__icontains=search)

    # Category filter: several checkboxes share name="category" (e.g. Horror OR Action)
    categories = [value for value in request.GET.getlist("category") if value in Movie.Category.values]
    if categories:
        movies = movies.filter(category__in=categories)

    # Age rating filter
    age_rating = request.GET.get("age_rating", "")
    if age_rating in Movie.AgeRating.values:
        movies = movies.filter(age_rating=age_rating)

    # Sorting
    sort = request.GET.get("sort", "newest")
    if sort not in SORT_OPTIONS:
        sort = "newest"
    movies = movies.order_by(*SORT_OPTIONS[sort][1])

    # Pagination (after annotate): keep the current search/filters/sort in the page links
    page = Paginator(movies, MOVIES_PER_PAGE).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)

    return render(request, "movies/all_movies.html", {
        "page": page,
        "movies": page.object_list,
        "total": page.paginator.count,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "sort_options": [(value, label) for value, (label, _ordering) in SORT_OPTIONS.items()],
        "search": search,
        "selected_categories": categories,
        "selected_age_rating": age_rating,
        "selected_sort": sort,
        "query_string": query.urlencode(),
        "is_filtered": bool(search or categories or age_rating),
    })


def top_movies_view(request: HttpRequest):
    movies = (
        with_ratings(Movie.objects.all()).filter(reviews_count__gt=0)
        .order_by("-avg_score", "-reviews_count", "title")[0:10]
    )
    return render(request, "movies/top_movies.html", {"movies": movies})


def cast_in_billing_order(movie: Movie):
    """Actors in the order they were added to the cast (top-billed first), like IMDb."""
    links = Casting.objects.filter(movie=movie).select_related("actor")
    return [link.actor for link in links]


def rating_breakdown(reviews):
    """[(score, count, percent), ...] from 5 down to 1 for the rating bars."""
    counts = dict(reviews.values_list("score").annotate(n=Count("id")).order_by())
    total = sum(counts.values())
    return [(score, counts.get(score, 0), round(counts.get(score, 0) * 100 / total) if total else 0)
            for score in range(5, 0, -1)]


def movie_detail_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.save()
            messages.success(request, _("Thanks! Your review of “%(title)s” was posted.") % {"title": movie.title})
            return redirect(reverse("movies:movie_detail_view", args=[movie.id]) + "#reviews")
        messages.error(request, _("Your review was not posted. Please fix the errors below."))
    else:
        review_form = ReviewForm()

    reviews = movie.reviews.all()
    similar_movies = (
        with_ratings(Movie.objects.filter(category=movie.category).exclude(pk=movie.pk))
        .order_by(F("avg_score").desc(nulls_last=True), "-release_year")[0:6]
    )
    return render(request, "movies/movie_detail.html", {
        "movie": movie,
        "cast": cast_in_billing_order(movie),
        "gallery": movie.gallery.all(),
        "reviews": reviews,
        "avg_score": reviews.aggregate(avg=Avg("score"))["avg"],
        "breakdown": rating_breakdown(reviews),
        "similar_movies": similar_movies,
        "in_watchlist": movie.id in request.session.get("watchlist", []),
        "review_form": review_form,
    })


def add_movie_view(request: HttpRequest):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, _("“%(title)s” was added.") % {"title": movie.title})
            return redirect("movies:movie_detail_view", movie_id=movie.id)
        messages.error(request, _("The movie was not saved. Please fix the errors below."))
    else:
        form = MovieForm()

    return render(request, "movies/movie_form.html", {"form": form, "title": _("Add Movie")})


def _render_edit_page(request: HttpRequest, movie: Movie, form: MovieForm, image_form: MovieImageForm):
    return render(request, "movies/movie_form.html", {
        "form": form,
        "image_form": image_form,
        "movie": movie,
        "gallery": movie.gallery.all(),
        "title": _("Edit Movie"),
    })


def update_movie_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, _("Changes to “%(title)s” were saved.") % {"title": movie.title})
            return redirect("movies:movie_detail_view", movie_id=movie.id)
        messages.error(request, _("The changes were not saved. Please fix the errors below."))
    else:
        form = MovieForm(instance=movie)

    return _render_edit_page(request, movie, form, MovieImageForm())


@require_POST
def add_gallery_image_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, pk=movie_id)
    image_form = MovieImageForm(request.POST, request.FILES)
    if image_form.is_valid():
        image = image_form.save(commit=False)
        image.movie = movie
        image.save()
        messages.success(request, _("The image was added to the gallery."))
        return redirect(reverse("movies:update_movie_view", args=[movie.id]) + "#gallery")

    messages.error(request, _("The image was not uploaded. Please choose a valid image file."))
    return _render_edit_page(request, movie, MovieForm(instance=movie), image_form)


@require_POST
def delete_gallery_image_view(request: HttpRequest, movie_id: int, image_id: int):
    image = get_object_or_404(MovieImage, pk=image_id, movie_id=movie_id)
    image.image.delete(save=False)  # remove the file from media/ too
    image.delete()
    messages.success(request, _("The image was removed from the gallery."))
    return redirect(reverse("movies:update_movie_view", args=[movie_id]) + "#gallery")


def delete_movie_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, pk=movie_id)

    if request.method == "POST":
        title = movie.title  # keep the name for the message before the movie is gone
        movie.delete()  # reviews and gallery records are removed by CASCADE
        messages.success(request, _("“%(title)s” was deleted.") % {"title": title})
        return redirect("movies:all_movies_view")

    return render(request, "main/confirm_delete.html", {
        "item_name": movie.title,
        "item_type": "movie",
        "cancel_url": reverse("movies:movie_detail_view", args=[movie.id]),
    })


# ---------- Watchlist (stored in the visitor's session, no account needed) ----------

def watchlist_view(request: HttpRequest):
    ids = request.session.get("watchlist", [])
    movies = with_ratings(Movie.objects.filter(id__in=ids))
    # keep the order the visitor added them, newest first
    order = {movie_id: index for index, movie_id in enumerate(reversed(ids))}
    movies = sorted(movies, key=lambda m: order.get(m.id, 0))
    return render(request, "movies/watchlist.html", {"movies": movies})


@require_POST
def toggle_watchlist_view(request: HttpRequest, movie_id: int):
    movie = get_object_or_404(Movie, pk=movie_id)
    ids = request.session.get("watchlist", [])
    if movie.id in ids:
        ids.remove(movie.id)
    else:
        ids.append(movie.id)
    request.session["watchlist"] = ids

    # JavaScript (fetch) asks for JSON so the page can update without reloading
    if request.headers.get("X-Requested-With") == "fetch":
        return JsonResponse({"in_watchlist": movie.id in ids, "count": len(ids)})

    next_url = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = reverse("movies:movie_detail_view", args=[movie.id])
    return redirect(next_url)


@require_POST
def toggle_like_view(request: HttpRequest, movie_id: int):
    """Like / unlike a movie. The session remembers which movies this visitor liked,
    so each visitor can only add one like per movie."""
    movie = get_object_or_404(Movie, pk=movie_id)
    liked = request.session.get("liked", [])
    if movie.id in liked:
        liked.remove(movie.id)
        Movie.objects.filter(pk=movie.id, likes__gt=0).update(likes=F("likes") - 1)
    else:
        liked.append(movie.id)
        Movie.objects.filter(pk=movie.id).update(likes=F("likes") + 1)
    request.session["liked"] = liked
    movie.refresh_from_db(fields=["likes"])

    if request.headers.get("X-Requested-With") == "fetch":
        return JsonResponse({"liked": movie.id in liked, "likes": movie.likes})

    next_url = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = reverse("movies:movie_detail_view", args=[movie.id])
    return redirect(next_url)


def search_suggestions_view(request: HttpRequest):
    """JSON used by the live search box in the navbar."""
    query = request.GET.get("q", "").strip()
    if len(query) < 2:
        return JsonResponse({"movies": [], "actors": []})

    movies = Movie.objects.filter(title__icontains=query)[0:6]
    actors = Actor.objects.filter(name__icontains=query)[0:3]
    return JsonResponse({
        "movies": [
            {
                "title": movie.title,
                "year": movie.release_year,
                "extra": movie.director,
                "image": movie.featured_image.url,
                "url": reverse("movies:movie_detail_view", args=[movie.id]),
            }
            for movie in movies
        ],
        "actors": [
            {
                "title": actor.name,
                "image": actor.avatar.url,
                "url": reverse("actors:actor_detail_view", args=[actor.id]),
            }
            for actor in actors
        ],
    })
