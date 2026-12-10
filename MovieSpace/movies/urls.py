from django.urls import path

from . import views

app_name = "movies"

urlpatterns = [
    path("", views.movie_list_view, name="movie_list"),
    path("add/", views.movie_create_view, name="movie_create"),
    path("imdb/refresh/", views.imdb_refresh_view, name="imdb_refresh"),
    path("favorites/", views.favorites_view, name="favorites"),
    path("<int:movie_id>/favorite/", views.favorite_toggle_view, name="favorite_toggle"),
    path("<int:movie_id>/", views.movie_detail_view, name="movie_detail"),
    path("<int:movie_id>/edit/", views.movie_update_view, name="movie_update"),
    path("<int:movie_id>/delete/", views.movie_delete_view, name="movie_delete"),
    path("<int:movie_id>/reviews/<int:review_id>/delete/", views.review_delete_view, name="review_delete"),
    path("<int:movie_id>/gallery/add/", views.gallery_add_view, name="gallery_add"),
    path("<int:movie_id>/gallery/<int:image_id>/delete/", views.gallery_delete_view, name="gallery_delete"),
]
