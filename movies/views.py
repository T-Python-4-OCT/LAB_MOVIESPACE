# Handle movie listings and submissions.
from django.shortcuts import get_object_or_404, redirect, render
from .forms import MovieForm


from .models import Movie

def all_movies(request):
    search_query = request.GET.get("q", "").strip()
    selected_category = request.GET.get("category", "")
    selected_age_rating = request.GET.get("age_rating", "")

    movies = Movie.objects.all().order_by("title")

    if search_query:
        movies = movies.filter(title__icontains=search_query)

    if selected_category in Movie.Category.values:
        movies = movies.filter(category=selected_category)

    if selected_age_rating in Movie.AgeRating.values:
        movies = movies.filter(age_rating=selected_age_rating)

    context = {
        "movies": movies,
        "search_query": search_query,
        "selected_category": selected_category,
        "selected_age_rating": selected_age_rating,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
    }

    return render(request, "movies/all_movies.html", context)


def movie_create(request):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("all_movies")
    else:
        form = MovieForm()

    return render(request, "movies/movie_form.html", {"form": form})

def movie_edit(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            return redirect("all_movies")
    else:
        form = MovieForm(instance=movie)

    return render(
        request,
        "movies/movie_form.html",
        {"form": form, "movie": movie},
    )


def movie_detail(request, movie_id):
    movie = get_object_or_404(
        Movie.objects.prefetch_related("cast", "gallery", "reviews"),
        pk=movie_id,
    )

    return render(request, "movies/movie_detail.html", {"movie": movie})
