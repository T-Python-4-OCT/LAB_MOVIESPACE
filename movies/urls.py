from django.urls import path
from . import views

app_name = 'movies'

urlpatterns = [
    path('', views.movie_list, name='movie_list'),
    path('add/', views.movie_create, name='movie_create'),
    path('<int:movie_id>/', views.movie_detail, name='movie_detail'),
    path('<int:movie_id>/edit/', views.movie_update, name='movie_update'),
    path('<int:movie_id>/delete/', views.movie_delete, name='movie_delete'),
    path('<int:movie_id>/gallery/add/', views.gallery_add, name='gallery_add'),
    path('gallery/<int:image_id>/delete/', views.gallery_delete, name='gallery_delete'),
    path('reviews/<int:review_id>/delete/', views.review_delete, name='review_delete'),
]
