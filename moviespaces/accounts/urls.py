from django.urls import path
from accounts.views import MovieLoginView, MovieLogoutView, register, profile, edit_profile, toggle_favorite, toggle_bookmark

app_name = "accounts"
urlpatterns = [
    path("register/", register, name="register"),
    path("login/", MovieLoginView.as_view(), name="login"),
    path("logout/", MovieLogoutView.as_view(), name="logout"),
    path("profile/", profile, name="profile"),
    path("profile/edit/", edit_profile, name="profile_edit"),
    path("favorites/<int:movie_id>/toggle/", toggle_favorite, name="toggle_favorite"),
    path("bookmarks/<int:movie_id>/toggle/", toggle_bookmark, name="toggle_bookmark"),
]
