from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpRequest
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError, transaction
from django.db.models import Avg
from django.contrib import messages
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from movies.models import Movie
from .models import Profile, Bookmark


def safe_next(request: HttpRequest):
    next_url = request.GET.get("next", "/")
    if next_url.startswith("/accounts/"):
        return "/"
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return "/"


def sign_up(request: HttpRequest):

    if request.method == "POST":

        try:
            with transaction.atomic():
                new_user = User.objects.create_user(
                    username=request.POST["username"],
                    password=request.POST["password"],
                    email=request.POST["email"],
                    first_name=request.POST["first_name"],
                    last_name=request.POST["last_name"],
                )
                new_user.save()

                profile = Profile(
                    user=new_user,
                    about=request.POST["about"],
                    imdb_link=request.POST["imdb_link"],
                    avatar=request.FILES.get("avatar", Profile.avatar.field.get_default()),
                )
                profile.save()

            messages.success(request, "Registered user successfully", "alert-success")
            return redirect("accounts:sign_in")

        except IntegrityError:
            messages.error(request, "Please choose another username", "alert-danger")
        except Exception as e:
            messages.error(request, "Couldn't register user. Try again", "alert-danger")
            print(e)

    return render(request, "accounts/signup.html")


def update_user_profile(request: HttpRequest):

    if not request.user.is_authenticated:
        messages.warning(request, "Only registered users can update their profile", "alert-warning")
        return redirect(f"{reverse('accounts:sign_in')}?next={request.path}")

    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":

        try:
            with transaction.atomic():
                user: User = request.user

                user.first_name = request.POST["first_name"]
                user.last_name = request.POST["last_name"]
                user.email = request.POST["email"]
                user.save()

                profile.about = request.POST["about"]
                profile.imdb_link = request.POST["imdb_link"]
                if "avatar" in request.FILES:
                    profile.avatar = request.FILES["avatar"]
                profile.save()

            messages.success(request, "Updated profile successfully", "alert-success")
        except Exception as e:
            messages.error(request, "Couldn't update profile", "alert-danger")
            print(e)

    return render(request, "accounts/update_profile.html")


def sign_in(request: HttpRequest):

    if request.method == "POST":

        user = authenticate(
            request,
            username=request.POST.get("username", ""),
            password=request.POST.get("password", ""),
        )
        if user:
            login(request, user)
            messages.success(request, "Logged in successfully", "alert-success")
            return redirect(safe_next(request))
        else:
            messages.error(request, "Please try again. Your credentials are wrong", "alert-danger")

    return render(request, "accounts/signin.html")


def log_out(request: HttpRequest):

    logout(request)
    messages.success(request, "Logged out successfully", "alert-warning")

    return redirect(safe_next(request))


def user_profile_view(request: HttpRequest, user_name):

    try:
        profile_user = User.objects.get(username=user_name)
        if not Profile.objects.filter(user=profile_user).first():
            new_profile = Profile(user=profile_user)
            new_profile.save()
    except User.DoesNotExist:
        messages.error(request, "User not found", "alert-danger")
        return redirect("main:home")

    reviews = profile_user.reviews.select_related("movie").order_by("-created_at")

    bookmarked_movies = None
    if request.user == profile_user:
        bookmarked_movies = (
            Movie.objects.filter(bookmark__user=profile_user)
            .annotate(avg_rating=Avg("reviews__score"))
            .order_by("-bookmark__created_at")
        )

    return render(request, "accounts/profile.html", {
        "profile_user": profile_user,
        "reviews": reviews,
        "bookmarked_movies": bookmarked_movies,
    })


def toggle_bookmark(request: HttpRequest, movie_id):

    if not request.user.is_authenticated:
        messages.warning(request, "Only registered users can bookmark movies", "alert-warning")
        next_url = reverse("movies:detail", args=[movie_id])
        return redirect(f"{reverse('accounts:sign_in')}?next={next_url}")

    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        bookmark = Bookmark.objects.filter(user=request.user, movie=movie).first()
        if bookmark:
            bookmark.delete()
            messages.success(request, f'Removed "{movie.title}" from your bookmarks.')
        else:
            Bookmark.objects.create(user=request.user, movie=movie)
            messages.success(request, f'Added "{movie.title}" to your bookmarks.')

    return redirect("movies:detail", movie_id=movie.id)