from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from actors.models import Actor
from accounts.models import Bookmark
from .forms import MovieForm, MovieImageForm
from .models import Movie, MovieImage
from reviews.forms import ReviewForm
from reviews.models import Review


def home(request):
    movies = Movie.objects.annotate(average_rating=Avg("reviews__score")).prefetch_related("cast", "credits")
    top_actors = Actor.objects.annotate(movie_count=Count("movies")).order_by("-movie_count", "name")[:5]
    latest_reviews = Review.objects.select_related("movie")[:5]
    return render(request, "home.html", {
        "movies": movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
    })


def movie_list(request):
    movies = Movie.objects.annotate(average_rating=Avg("reviews__score")).prefetch_related("cast", "credits").order_by("-release_year", "title")
    query = request.GET.get("q", "").strip()
    selected_categories = [
        value for value in request.GET.getlist("category")
        if value in dict(Movie.CATEGORY_CHOICES)
    ]
    age_rating = request.GET.get("age_rating", "")

    if query:
        movies = movies.filter(title__icontains=query)
    if selected_categories:
        category_filter = Q()
        for category in selected_categories:
            category_filter |= Q(category=category)
        movies = movies.filter(category_filter)
    if age_rating in dict(Movie.AGE_RATING_CHOICES):
        movies = movies.filter(age_rating=age_rating)

    query_params = request.GET.copy()
    query_params.pop("page", None)
    movies_page = Paginator(movies, 6).get_page(request.GET.get("page"))

    return render(request, "movies/movie_list.html", {
        "movies": movies_page,
        "query": query,
        "selected_categories": selected_categories,
        "selected_age_rating": age_rating,
        "categories": Movie.CATEGORY_CHOICES,
        "age_ratings": Movie.AGE_RATING_CHOICES,
        "pagination_query": query_params.urlencode(),
    })

def movie_detail(request, pk):
    movie = get_object_or_404(
        Movie.objects.prefetch_related("cast", "credits", "gallery", "reviews__user"),
        pk=pk,
    )
    is_bookmarked = False
    if request.user.is_authenticated:
        is_bookmarked = Bookmark.objects.filter(profile__user=request.user, movie=movie).exists()
    return render(request, "movies/movie_detail.html", {
        "movie": movie,
        "review_form": ReviewForm(),
        "is_bookmarked": is_bookmarked,
    })


@permission_required("movies.add_movie", raise_exception=True)
def movie_create(request):
    form = MovieForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        movie = form.save()
        messages.success(request, f"{movie.title} was added successfully.")
        return redirect("movies:detail", pk=movie.pk)
    return render(request, "movies/movie_form.html", {"form": form, "page_title": "Add Movie"})

@permission_required("movies.change_movie", raise_exception=True)
def movie_edit(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    movie_form = MovieForm(request.POST or None, request.FILES or None, instance=movie)
    gallery_form = MovieImageForm()
    if request.method == "POST" and movie_form.is_valid():
        movie = movie_form.save()
        messages.success(request, f"{movie.title} was updated successfully.")
        return redirect("movies:edit", pk=movie.pk)
    return render(request, "movies/movie_form.html", {
        "form": movie_form,
        "movie": movie,
        "gallery_form": gallery_form,
        "page_title": f"Edit {movie.title}",
    })

@permission_required("movies.delete_movie", raise_exception=True)
def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        title = movie.title
        movie.delete()
        messages.success(request, f"{title} was deleted successfully.")
        return redirect("movies:list")
    return render(request, "movies/movie_confirm_delete.html", {"movie": movie})

@permission_required("movies.change_movie", raise_exception=True)
def gallery_image_add(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        form = MovieImageForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.movie = movie
            photo.save()
            messages.success(request, "Gallery photo was added successfully.")
            return redirect("movies:edit", pk=movie.pk)
        movie_form = MovieForm(instance=movie)
        return render(request, "movies/movie_form.html", {
            "form": movie_form,
            "movie": movie,
            "gallery_form": form,
            "page_title": f"Edit {movie.title}",
        })
    return redirect("movies:edit", pk=movie.pk)

@permission_required("movies.change_movie", raise_exception=True)
def gallery_image_delete(request, pk, image_pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        photo = get_object_or_404(MovieImage, pk=image_pk, movie=movie)
        if photo.image:
            photo.image.delete(save=False)
        photo.delete()
        messages.success(request, "Gallery photo was deleted successfully.")
    return redirect("movies:edit", pk=movie.pk)

