from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("signup/", views.sign_up_view, name="sign_up_view"),
    path("signin/", views.sign_in_view, name="sign_in_view"),
    path("logout/", views.log_out_view, name="log_out_view"),
    path("profile/update/", views.update_profile_view, name="update_profile_view"),
    path("profile/<user_name>/", views.user_profile_view, name="user_profile_view"),
]