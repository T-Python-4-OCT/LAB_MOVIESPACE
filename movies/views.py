from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Count
from actors.models import Actor
from .forms import MovieForm, MovieImageForm
from .models import Movie, MovieImage
from reviews.forms import ReviewForm
from reviews.models import Review


def home(request):
    movies = Movie.objects.prefetch_related("cast", "credits")
    top_actors = Actor.objects.annotate(movie_count=Count("movies")).order_by("-movie_count", "name")[:5]
    latest_reviews = Review.objects.select_related("movie")[:5]
    return render(request, "home.html", {
        "movies": movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
    })


def movie_list(request):
    movies = Movie.objects.prefetch_related("cast", "credits").all()
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    age_rating = request.GET.get("age_rating", "")

    if query:
        movies = movies.filter(title__icontains=query)
    if category in dict(Movie.CATEGORY_CHOICES):
        movies = movies.filter(category=category)
    if age_rating in dict(Movie.AGE_RATING_CHOICES):
        movies = movies.filter(age_rating=age_rating)

    return render(request, "movies/movie_list.html", {
        "movies": movies,
        "query": query,
        "selected_category": category,
        "selected_age_rating": age_rating,
        "categories": Movie.CATEGORY_CHOICES,
        "age_ratings": Movie.AGE_RATING_CHOICES,
    })


def movie_detail(request, pk):
    movie = get_object_or_404(
        Movie.objects.prefetch_related("cast", "credits", "gallery", "reviews"),
        pk=pk,
    )
    return render(request, "movies/movie_detail.html", {"movie": movie, "review_form": ReviewForm()})


def movie_create(request):
    form = MovieForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        movie = form.save()
        return redirect("movies:detail", pk=movie.pk)
    return render(request, "movies/movie_form.html", {"form": form, "page_title": "Add Movie"})


def movie_edit(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    movie_form = MovieForm(request.POST or None, request.FILES or None, instance=movie)
    gallery_form = MovieImageForm()
    if request.method == "POST" and movie_form.is_valid():
        movie_form.save()
        return redirect("movies:edit", pk=movie.pk)
    return render(request, "movies/movie_form.html", {
        "form": movie_form,
        "movie": movie,
        "gallery_form": gallery_form,
        "page_title": f"Edit {movie.title}",
    })


def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        movie.delete()
        return redirect("movies:list")
    return render(request, "movies/movie_confirm_delete.html", {"movie": movie})


def gallery_image_add(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        form = MovieImageForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.movie = movie
            photo.save()
            return redirect("movies:edit", pk=movie.pk)
        movie_form = MovieForm(instance=movie)
        return render(request, "movies/movie_form.html", {
            "form": movie_form,
            "movie": movie,
            "gallery_form": form,
            "page_title": f"Edit {movie.title}",
        })
    return redirect("movies:edit", pk=movie.pk)


def gallery_image_delete(request, pk, image_pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        photo = get_object_or_404(MovieImage, pk=image_pk, movie=movie)
        photo.image.delete(save=False)
        photo.delete()
    return redirect("movies:edit", pk=movie.pk)
