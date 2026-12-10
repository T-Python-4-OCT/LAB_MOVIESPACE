
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('manage/movies/', views.manage_movies, name='manage_movies'),

    path('manage/movies/add/', views.add_movie, name='add_movie'),

    path('manage/movies/<int:movie_id>/edit/', views.edit_movie, name='edit_movie'),

    path('manage/movies/<int:movie_id>/delete/', views.delete_movie, name='delete_movie'),

    path('movies/<int:movie_id>/', views.movie_detail, name='movie_detail'),

    path('movies/', views.all_movies, name='all_movies'),

    path(
        'manage/movies/<int:movie_id>/images/<int:image_id>/delete/',
        views.delete_movie_image,
        name='delete_movie_image'
    ),

    path(
        'movies/<int:movie_id>/bookmark/',
        views.toggle_bookmark,
        name='toggle_bookmark'
    ),

    path(
    'movies/bookmarks/',
    views.my_bookmarks,
    name='my_bookmarks'
    ),
]
