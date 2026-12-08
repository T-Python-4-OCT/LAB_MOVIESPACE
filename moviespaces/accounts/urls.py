from django.urls import path
from accounts.views import MovieLoginView, MovieLogoutView, register

app_name = "accounts"
urlpatterns = [
    path("register/", register, name="register"),
    path("login/", MovieLoginView.as_view(), name="login"),
    path("logout/", MovieLogoutView.as_view(), name="logout"),
]
