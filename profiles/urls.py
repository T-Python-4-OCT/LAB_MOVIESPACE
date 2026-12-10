from django.urls import path

from . import views

app_name = "profiles"

urlpatterns = [
    path("profile/", views.profile_view, name="profile"),
    path("bookmarks/", views.bookmark_list, name="bookmarks"),
    path("bookmarks/<int:movie_id>/toggle/", views.bookmark_toggle, name="bookmark_toggle"),
]
