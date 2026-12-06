from django.urls import path

from . import views

app_name = "movies"

urlpatterns = [
    path("all/", views.all_movies_view, name="all_movies_view"),
    path("top/", views.top_movies_view, name="top_movies_view"),
    path("watchlist/", views.watchlist_view, name="watchlist_view"),
    path("suggestions/", views.search_suggestions_view, name="search_suggestions_view"),
    path("new/", views.add_movie_view, name="add_movie_view"),
    path("<int:movie_id>/detail/", views.movie_detail_view, name="movie_detail_view"),
    path("<int:movie_id>/update/", views.update_movie_view, name="update_movie_view"),
    path("<int:movie_id>/delete/", views.delete_movie_view, name="delete_movie_view"),
    path("<int:movie_id>/like/", views.toggle_like_view, name="toggle_like_view"),
    path("<int:movie_id>/watchlist/", views.toggle_watchlist_view, name="toggle_watchlist_view"),
    path("<int:movie_id>/gallery/add/", views.add_gallery_image_view, name="add_gallery_image_view"),
    path("<int:movie_id>/gallery/<int:image_id>/delete/", views.delete_gallery_image_view, name="delete_gallery_image_view"),
]
