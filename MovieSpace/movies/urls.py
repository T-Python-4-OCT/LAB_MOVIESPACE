from django.urls import path
from . import views

app_name = "movies"

urlpatterns = [
    path("", views.all_movies_view, name="all_movies_view"),
    path("add/", views.add_movie_view, name="add_movie_view"),
    path("<int:movie_id>/", views.movie_detail_view, name="movie_detail_view"),
    path("<int:movie_id>/edit/", views.update_movie_view, name="update_movie_view"),
    path("<int:movie_id>/delete/", views.delete_movie_view, name="delete_movie_view"),
    path("<int:movie_id>/bookmark/", views.bookmark_movie_view, name="bookmark_movie_view"),
    path("<int:movie_id>/images/add/", views.add_movie_image_view, name="add_movie_image_view"),
    path("images/<int:image_id>/delete/", views.delete_movie_image_view, name="delete_movie_image_view"),
    path("reviews/<int:review_id>/delete/", views.delete_review_view, name="delete_review_view"),
]