from django.shortcuts import render, redirect
from actors.models import Actor
from .models import Movie, Review, MovieImage
from .forms import MovieForm, ReviewForm
from datetime import timedelta
from django.utils import timezone
from django.contrib import messages
from django.db.models import Avg
from django.core.paginator import Paginator
from django.db import transaction


def home_view(request):
    recent_movies = Movie.objects.annotate(avg_rating=Avg("reviews__score")).order_by("-id")[:5]
    latest_reviews = Review.objects.order_by("-created_at")[:5]

    actors = Actor.objects.all()
    top_actors = sorted(actors, key=lambda actor: actor.movies.count(), reverse=True)[:4]

    week_ago = timezone.now() - timedelta(days=7)
    top_movies = []
    for movie in Movie.objects.annotate(avg_rating=Avg("reviews__score")):
        scores = [review.score for review in movie.reviews.filter(created_at__gte=week_ago)]
        if scores:
            movie.week_rating = sum(scores) / len(scores)
            top_movies.append(movie)
    top_movies = sorted(top_movies, key=lambda movie: movie.week_rating, reverse=True)[:5]

    context = {
        "recent_movies": recent_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
        "top_movies": top_movies,
    }
    return render(request, "movies/home.html", context)



def movie_list_view(request):
    query = request.GET.get("q", "")
    selected_categories = request.GET.getlist("category")
    age_rating = request.GET.get("age_rating", "")

    movies = Movie.objects.annotate(avg_rating=Avg("reviews__score")).order_by("-release_year")

    if query:
        movies = movies.filter(title__icontains=query)

    if selected_categories:
        movies = movies.filter(category__in=selected_categories)

    if age_rating:
         movies = movies.filter(age_rating=age_rating)

    paginator = Paginator(movies, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "query": query,
        "selected_categories": selected_categories,
        "age_rating": age_rating,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
    }
    return render(request, "movies/movie_list.html", context)



def movie_detail_view(request, movie_id):
    movie = Movie.objects.get(id=movie_id)
    average_rating = movie.reviews.aggregate(avg=Avg("score"))["avg"]

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("accounts:login")
        form = ReviewForm(request.POST)
        if form.is_valid():
            Review.objects.create(
                movie=movie,
                user=request.user,
                text=form.cleaned_data["text"],
                score=form.cleaned_data["score"],
            )
            messages.success(request, "Review added successfully!")
            return redirect("movies:movie_detail", movie_id=movie.id)
    else:
        form = ReviewForm()

    context = {
        "movie": movie,
        "cast": movie.cast.all(),
        "images": movie.images.all(),
        "reviews": movie.reviews.order_by("-created_at"),
        "form": form,
        "average_rating": average_rating,
    }
    return render(request, "movies/movie_detail.html", context)


def movie_add_view(request):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, "Movie added successfully!")
            return redirect("movies:movie_detail", movie_id=movie.id)
    else:
        form = MovieForm()

    context = {
        "form": form,
        "page_title": "Add Movie",
    }
    return render(request, "movies/movie_form.html", context)



def movie_edit_view(request, movie_id):
    movie = Movie.objects.get(id=movie_id)

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, "Movie updated successfully!")
            return redirect("movies:movie_detail", movie_id=movie.id)
    else:
        form = MovieForm(instance=movie)

    context = {
        "form": form,
        "movie": movie,
        "images": movie.images.all(),
        "page_title": "Edit Movie",
    }
    return render(request, "movies/movie_form.html", context)




def movie_delete_view(request, movie_id):
    movie = Movie.objects.get(id=movie_id)

    if request.method == "POST":
        movie.delete()
        messages.success(request, "Movie deleted successfully!")
        return redirect("movies:movie_list")

    return render(request, "movies/movie_confirm_delete.html", {"movie": movie})



def gallery_add_view(request, movie_id):
    if not request.user.is_staff:
        return redirect("movies:home")

    movie = Movie.objects.get(id=movie_id)

    if request.method == "POST":
        with transaction.atomic():
            for image in request.FILES.getlist("images"):
                MovieImage.objects.create(movie=movie, image=image)
        messages.success(request, "Gallery images added successfully!")

    return redirect("movies:movie_edit", movie_id=movie.id)



def gallery_delete_view(request, image_id):
    image = MovieImage.objects.get(id=image_id)
    movie_id = image.movie.id

    if request.method == "POST":
        image.delete()
        messages.success(request, "Image removed successfully!")

    return redirect("movies:movie_edit", movie_id=movie_id)