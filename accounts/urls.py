from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("signup/", views.signup_view, name="signup_view"),
    path("login/", views.login_view, name="login_view"),
    path("logout/", views.logout_view, name="logout_view"),
    path("profile/edit/", views.edit_profile_view, name="edit_profile_view"),
    path("profile/<str:username>/", views.profile_view, name="profile_view"),
]