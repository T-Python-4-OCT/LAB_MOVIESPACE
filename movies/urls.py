from django.urls import path
from . import views


# Movie page URL.
urlpatterns = [
    path("", views.all_movies, name="all_movies"),
    path("add/", views.movie_create, name="movie_create"),
    path("<int:movie_id>/", views.movie_detail, name="movie_detail"),
    path("<int:movie_id>/edit/", views.movie_edit, name="movie_edit"),
    path("<int:movie_id>/delete/", views.movie_delete, name="movie_delete"),
]
