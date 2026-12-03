from django.urls import path
from . import views


# Movie page URL.
urlpatterns = [
    path("", views.all_movies, name="all_movies"),
    path("add/", views.movie_create, name="movie_create"),
]