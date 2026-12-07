from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .models import Movie, MovieImage
from django.db.models import Avg, Count
from django.core.paginator import Paginator
from .forms import MovieForm, ReviewForm, MovieImageForm
from urllib.parse import urlparse, parse_qs
from django.contrib import messages



def all_movies(request):

    movies = Movie.objects.annotate(
        average_rating=Avg("reviews__score"),
        reviews_count=Count("reviews")
    ).order_by("-release_year")

    q = request.GET.get("q", "")
    categories = request.GET.getlist("category")
    age_rating = request.GET.get("age_rating", "")

    if q:
        movies = movies.filter(title__icontains=q)

    if categories:
        movies = movies.filter(category__in=categories)

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    paginator = Paginator(movies, 4)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "movies": page_obj,
        "page_obj": page_obj,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "q": q,
        "selected_categories": categories,
        "selected_age_rating": age_rating,
    }

    return render(request, "movies/all_movies.html", context)


def get_youtube_embed_url(url):
    if not url:
        return ""

    parsed_url = urlparse(url)
    video_id = ""

    if parsed_url.hostname in ["www.youtube.com", "youtube.com", "m.youtube.com"]:
        if parsed_url.path == "/watch":
            video_id = parse_qs(parsed_url.query).get("v", [""])[0]
        elif parsed_url.path.startswith("/embed/"):
            video_id = parsed_url.path.split("/embed/")[1].split("/")[0]
        elif parsed_url.path.startswith("/shorts/"):
            video_id = parsed_url.path.split("/shorts/")[1].split("/")[0]

    elif parsed_url.hostname in ["youtu.be", "www.youtu.be"]:
        video_id = parsed_url.path.strip("/").split("/")[0]

    if video_id:
        return f"https://www.youtube.com/embed/{video_id}"

    return ""


def movie_detail(request, movie_id):

    movie = get_object_or_404(
    Movie.objects.annotate(
        average_rating=Avg("reviews__score"),
        reviews_count=Count("reviews")
    ),
    id=movie_id
)

    if request.method == "POST":

        form = ReviewForm(request.POST)

        if form.is_valid():

            review = form.save(commit=False)

            review.movie = movie

            review.save()
            messages.success(request, "Review submitted successfully.")

            return redirect("movie_detail", movie_id=movie.id)

    else:
        form = ReviewForm()

    context = {
        "movie": movie,
        "actors": movie.cast.all(),
        "reviews": movie.reviews.all().order_by("-created_at"),
        "gallery": movie.gallery.all(),
        "form": form,
        "trailer_embed_url": get_youtube_embed_url(movie.trailer_url),
    }

    return render(request, "movies/movie_detail.html", context)


def add_movie(request):

    if request.method == "POST":

        form = MovieForm(request.POST, request.FILES)

        if form.is_valid():
            movie = form.save()
            messages.success(request, "Movie added successfully.")
            return redirect("movie_detail", movie_id=movie.id)

    else:
        form = MovieForm()

    context = {
        "form": form,
        "page_title": "Add Movie",
        "button_text": "Add Movie",
    }

    return render(request, "movies/movie_form.html", context)

def edit_movie(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    gallery_form = MovieImageForm()

    if request.method == "POST":

        if "add_image" in request.POST:

            form = MovieForm(instance=movie)

            gallery_form = MovieImageForm(
                request.POST,
                request.FILES
            )

            if gallery_form.is_valid():

                photo = gallery_form.save(commit=False)

                photo.movie = movie

                photo.save()
                messages.success(request, "Gallery image added successfully.")

                return redirect("edit_movie", movie_id=movie.id)

        else:

            form = MovieForm(
                request.POST,
                request.FILES,
                instance=movie
            )

            if form.is_valid():

                form.save()
                messages.success(request, "Movie updated successfully.")

                return redirect("movie_detail", movie_id=movie.id)

    else:

        form = MovieForm(instance=movie)

    context = {
        "form": form,
        "movie": movie,
        "page_title": "Edit Movie",
        "button_text": "Save Changes",
        "gallery_form": gallery_form,
        "gallery": movie.gallery.all(),
        
    }

    return render(request, "movies/movie_form.html", context)


def delete_movie(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        movie.delete()
        messages.success(request, "Movie deleted successfully.")
        return redirect("all_movies")

    return render(
        request,
        "movies/delete_movie.html",
        {"movie": movie}
    )

@require_POST
def delete_movie_image(request, movie_id, image_id):

    movie = get_object_or_404(Movie, id=movie_id)

    photo = get_object_or_404(
        MovieImage,
        id=image_id,
        movie=movie
    )

    photo.delete()
    messages.success(request, "Gallery image deleted successfully.")

    return redirect("edit_movie", movie_id=movie.id)

