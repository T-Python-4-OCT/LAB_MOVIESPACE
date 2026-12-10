from django.urls import path
from . import views

app_name = "movies"
urlpatterns = [
    path("", views.home, name="home"),
    path("movies/", views.movie_list, name="list"),
    path("movies/add/", views.movie_create, name="create"),
    path("movies/<int:pk>/edit/", views.movie_edit, name="edit"),
    path("movies/<int:pk>/delete/", views.movie_delete, name="delete"),
    path("movies/<int:pk>/gallery/add/", views.gallery_image_add, name="gallery_add"),
    path("movies/<int:pk>/gallery/<int:image_pk>/delete/", views.gallery_image_delete, name="gallery_delete"),
    path("<int:pk>/", views.movie_detail, name="detail"),
]
