from django.urls import path
from . import views

app_name = "movies"

urlpatterns = [
    path("", views.home_view, name="home"),
    path("movies/", views.movie_list_view, name="movie_list"),
    path("movies/<int:movie_id>/", views.movie_detail_view, name="movie_detail"),
    path("movies/add/", views.movie_add_view, name="movie_add"),
    path("movies/<int:movie_id>/edit/", views.movie_edit_view, name="movie_edit"),
    path("movies/<int:movie_id>/delete/", views.movie_delete_view, name="movie_delete"),
    path("movies/<int:movie_id>/gallery/add/", views.gallery_add_view, name="gallery_add"),
    path("gallery/<int:image_id>/delete/", views.gallery_delete_view, name="gallery_delete"),
]