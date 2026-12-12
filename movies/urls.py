from django.urls import path
from . import views

app_name = "movies"

urlpatterns = [
    path("", views.all_movies, name="all_movies"),
    path("new/", views.add_movie, name="add_movie"),
    path("<int:movie_id>/", views.movie_detail, name="movie_detail"),
    path("<int:movie_id>/edit/", views.update_movie, name="update_movie"),
    path("<int:movie_id>/delete/", views.delete_movie, name="delete_movie"),
    path("<int:movie_id>/gallery/add/", views.add_gallery_image, name="add_gallery_image"),
    path("<int:movie_id>/gallery/<int:image_id>/delete/", views.delete_gallery_image, name="delete_gallery_image"),
    path("<int:movie_id>/reviews/<int:review_id>/delete/", views.delete_review, name="delete_review"),
]