from django.urls import path
from . import views

urlpatterns = [

    # Movies
    path('', views.all_movies, name='all_movies'),

    path('new/', views.add_movie, name='add_movie'),

    path('<int:movie_id>/detail/', views.movie_detail, name='movie_detail'),

    path('<int:movie_id>/update/', views.update_movie, name='update_movie'),

    path('<int:movie_id>/delete/', views.delete_movie, name='delete_movie'),

    # Reviews
    path('<int:movie_id>/review/', views.add_review, name='add_review'),

    # Bookmark
    path(
        'bookmark/<int:movie_id>/',
        views.toggle_bookmark,
        name='toggle_bookmark'
    ),

    # Gallery
    path('<int:movie_id>/gallery/add/', views.add_gallery_image, name='add_gallery_image'),

    path('gallery/<int:image_id>/delete/', views.delete_gallery_image, name='delete_gallery_image'),
    path('review/<int:review_id>/delete/',views.delete_review,name='delete_review'),

]