from django.urls import path

from .views import (
    EmailLoginView,
    EmailLogoutView,
    profile_update,
    signup,
    toggle_bookmark,
    user_profile,
)

urlpatterns = [
    path("accounts/signup/", signup, name="signup"),
    path("accounts/login/", EmailLoginView.as_view(), name="login"),
    path("accounts/logout/", EmailLogoutView.as_view(), name="logout"),
    path("accounts/profile/<int:user_id>/", user_profile, name="profile_detail"),
    path(
        "accounts/profile/<int:user_id>/edit/",
        profile_update,
        name="profile_update",
    ),
    path(
        "accounts/bookmarks/<int:movie_id>/",
        toggle_bookmark,
        name="toggle_bookmark",
    ),
]
