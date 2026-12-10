from django.urls import path
from . import views


urlpatterns = [
    path('', views.all_movies, name='all_movies'),
    path('add/', views.add_movie, name='add_movie'),
    path('<int:movie_id>/', views.movie_detail, name='movie_detail'),
    path('<int:movie_id>/gallery/add/', views.add_movie_image, name='add_movie_image'),
    path('<int:movie_id>/gallery/<int:image_id>/delete/',views.delete_movie_image,name='delete_movie_image'),
    path('<int:movie_id>/edit/', views.edit_movie, name='edit_movie'),
path('<int:movie_id>/delete/', views.delete_movie, name='delete_movie'),

]