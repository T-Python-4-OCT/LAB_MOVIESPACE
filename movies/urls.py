from django.urls import path

from . import views

app_name = "movies"

urlpatterns = [
    path("", views.movie_list, name="movie_list"),
    path("add/", views.movie_create, name="movie_create"),
    path("<int:movie_id>/", views.movie_detail, name="movie_detail"),
    path("<int:movie_id>/edit/", views.movie_edit, name="movie_edit"),
    path("<int:movie_id>/delete/", views.movie_delete, name="movie_delete"),
    path("<int:movie_id>/gallery/upload/", views.gallery_upload, name="gallery_upload"),
    path("gallery/<int:image_id>/delete/", views.gallery_image_delete, name="gallery_image_delete"),
]
