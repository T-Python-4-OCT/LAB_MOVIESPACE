
from django.urls import path

from . import views

app_name = "movies"

urlpatterns = [
    path("", views.movie_list, name="list"),
    path("new/", views.movie_create, name="create"),
    path("<int:movie_id>/", views.movie_detail, name="detail"),
    path("<int:movie_id>/edit/", views.movie_update, name="update"),
    path("<int:movie_id>/delete/", views.movie_delete, name="delete"),
    path( "<int:movie_id>/review/", views.review_create, name="review_create",),
path(   "<int:movie_id>/images/add/",   views.movie_image_add, name="image_add"),
path( "<int:movie_id>/images/<int:image_id>/delete/",  views.movie_image_delete,   name="image_delete"),

]