from django.contrib.auth import views as auth_views
from django.urls import path
from .views import bookmark_toggle, profile, register


app_name = "accounts"
urlpatterns = [
    path("register/", register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="registration/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/", profile, name="profile"),
    path("bookmarks/<int:pk>/toggle/", bookmark_toggle, name="bookmark_toggle"),
]
