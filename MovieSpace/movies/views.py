from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Avg, Count, F
from .models import Movie, MovieImage, Review
from .forms import MovieForm, ReviewForm, GalleryForm
from accounts.models import Bookmark


def all_movies_view(request: HttpRequest):

    query = request.GET.get("q", "").strip()
    selected_categories = request.GET.getlist("category")
    age_rating = request.GET.get("age_rating", "")
    sort = request.GET.get("sort", "")

    movies = Movie.objects.annotate(avg_score=Avg("reviews__score")).order_by("-release_year", "title")
    if query:
        movies = movies.filter(title__icontains=query)
    if selected_categories:
        movies = movies.filter(category__in=selected_categories)
    if age_rating:
        movies = movies.filter(age_rating=age_rating)
    if sort == "top_rated":
        movies = movies.order_by(F("avg_score").desc(nulls_last=True), "title")

    paginator = Paginator(movies, 4)
    page_obj = paginator.get_page(request.GET.get("page"))

    category_counts = dict(Movie.objects.values_list("category").annotate(total=Count("id")))
    categories = [(value, label, category_counts[value]) for value, label in Movie.Category.choices if value in category_counts]

    return render(request, "movies/all_movies.html", {
        "page_obj": page_obj,
        "query": query,
        "selected_categories": selected_categories,
        "age_rating": age_rating,
        "sort": sort,
        "categories": categories,
        "age_ratings": Movie.AgeRating.choices,
    })


def movie_detail_view(request: HttpRequest, movie_id: int):

    try:
        movie = Movie.objects.get(pk=movie_id)
    except Movie.DoesNotExist:
        return render(request, "404.html", status=404)

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Only registered users can add reviews. Sign in first.")
            return redirect("accounts:sign_in_view")

        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()
            messages.success(request, "Thanks! Your review was added.")
            return redirect("movies:movie_detail_view", movie_id=movie.id)
        messages.error(request, "Your review was not added. Pick a rating and write a comment.")
    else:
        form = ReviewForm()

    reviews = movie.reviews.order_by("-created_at")
    is_bookmarked = Bookmark.objects.filter(user=request.user, movie=movie).exists() if request.user.is_authenticated else False

    return render(request, "movies/movie_detail.html", {"movie": movie, "reviews": reviews, "form": form, "is_bookmarked": is_bookmarked})


def add_movie_view(request: HttpRequest):

    if not (request.user.is_staff and request.user.has_perm("movies.add_movie")):
        messages.warning(request, "You don't have permission to add movies.")
        return redirect("movies:all_movies_view")

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f'"{movie.title}" was added.')
            return redirect("movies:movie_detail_view", movie_id=movie.id)
        messages.error(request, "The movie was not added. Fix the errors below.")
    else:
        form = MovieForm()

    return render(request, "movies/movie_form.html", {"form": form, "title": "Add Movie"})


def update_movie_view(request: HttpRequest, movie_id: int):

    if not (request.user.is_staff and request.user.has_perm("movies.change_movie")):
        messages.warning(request, "You don't have permission to edit movies.")
        return redirect("movies:movie_detail_view", movie_id=movie_id)

    try:
        movie = Movie.objects.get(pk=movie_id)
    except Movie.DoesNotExist:
        return render(request, "404.html", status=404)

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{movie.title}" was updated.')
            return redirect("movies:movie_detail_view", movie_id=movie.id)
        messages.error(request, "The movie was not updated. Fix the errors below.")
    else:
        form = MovieForm(instance=movie)

    return render(request, "movies/movie_form.html", {
        "form": form,
        "gallery_form": GalleryForm(),
        "title": "Edit Movie",
        "movie": movie,
    })


def delete_movie_view(request: HttpRequest, movie_id: int):

    if not (request.user.is_staff and request.user.has_perm("movies.delete_movie")):
        messages.warning(request, "You don't have permission to delete movies.")
        return redirect("movies:movie_detail_view", movie_id=movie_id)

    try:
        movie = Movie.objects.get(pk=movie_id)
    except Movie.DoesNotExist:
        return render(request, "404.html", status=404)

    if request.method == "POST":
        movie.delete()
        messages.success(request, f'"{movie.title}" was deleted.')
        return redirect("movies:all_movies_view")

    return render(request, "movies/movie_confirm_delete.html", {"movie": movie})


def add_movie_image_view(request: HttpRequest, movie_id: int):

    if not (request.user.is_staff and request.user.has_perm("movies.change_movie")):
        messages.warning(request, "You don't have permission to edit movies.")
        return redirect("movies:movie_detail_view", movie_id=movie_id)

    try:
        movie = Movie.objects.get(pk=movie_id)
    except Movie.DoesNotExist:
        return render(request, "404.html", status=404)

    if request.method != "POST":
        return redirect("movies:update_movie_view", movie_id=movie.id)

    gallery_form = GalleryForm(request.POST, request.FILES)
    if gallery_form.is_valid():
        for image in gallery_form.cleaned_data["images"]:
            MovieImage.objects.create(movie=movie, image=image)
        messages.success(request, "Images added to the gallery.")
        return redirect("movies:update_movie_view", movie_id=movie.id)

    messages.error(request, "No images were added. Choose valid image files.")

    return render(request, "movies/movie_form.html", {
        "form": MovieForm(instance=movie),
        "gallery_form": gallery_form,
        "title": "Edit Movie",
        "movie": movie,
    })


def delete_movie_image_view(request: HttpRequest, image_id: int):

    try:
        movie_image = MovieImage.objects.get(pk=image_id)
    except MovieImage.DoesNotExist:
        return render(request, "404.html", status=404)

    movie_id = movie_image.movie.id

    if not (request.user.is_staff and request.user.has_perm("movies.change_movie")):
        messages.warning(request, "You don't have permission to edit movies.")
        return redirect("movies:movie_detail_view", movie_id=movie_id)

    if request.method == "POST":
        movie_image.delete()
        messages.success(request, "Image deleted from the gallery.")

    return redirect("movies:update_movie_view", movie_id=movie_id)


def delete_review_view(request: HttpRequest, review_id: int):

    try:
        review = Review.objects.get(pk=review_id)
    except Review.DoesNotExist:
        return render(request, "404.html", status=404)

    movie_id = review.movie.id

    if not (request.user.is_staff and request.user.has_perm("movies.delete_review")) and review.user != request.user:
        messages.warning(request, "You can't delete this review.")
        return redirect("movies:movie_detail_view", movie_id=movie_id)

    if request.method == "POST":
        review.delete()
        messages.success(request, "The review was deleted.")

    return redirect("movies:movie_detail_view", movie_id=movie_id)


def bookmark_movie_view(request: HttpRequest, movie_id: int):

    if not request.user.is_authenticated:
        messages.error(request, "Only registered users can bookmark movies. Sign in first.")
        return redirect("accounts:sign_in_view")

    if request.method == "POST":
        try:
            movie = Movie.objects.get(pk=movie_id)
            bookmark = Bookmark.objects.filter(user=request.user, movie=movie).first()
            if bookmark:
                bookmark.delete()
                messages.warning(request, f'"{movie.title}" was removed from your bookmarks.')
            else:
                Bookmark(user=request.user, movie=movie).save()
                messages.success(request, f'"{movie.title}" was added to your bookmarks.')
        except Movie.DoesNotExist:
            return render(request, "404.html", status=404)

    return redirect("movies:movie_detail_view", movie_id=movie_id)
