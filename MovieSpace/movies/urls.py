from django.urls import path
from . import views

app_name = 'movies'

urlpatterns = [
    path('', views.movie_list, name='list'),
    path('add/', views.movie_add, name='add'),
    path('<int:movie_id>/', views.movie_detail, name='detail'),
    path('<int:movie_id>/edit/', views.movie_edit, name='edit'),
    path('<int:movie_id>/delete/', views.movie_delete, name='delete'),
    path('<int:movie_id>/reviews/add/', views.add_review, name='add_review'),
    path('reviews/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('<int:movie_id>/gallery/add/', views.gallery_add, name='gallery_add'),
    path('gallery/<int:image_id>/delete/', views.gallery_delete, name='gallery_delete'),
]