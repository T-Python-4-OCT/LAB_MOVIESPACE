from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("signup/", views.sign_up, name="signup"),
    path("login/", views.log_in, name="login"),
    path("logout/", views.log_out, name="logout"),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
    path("users/", views.all_users, name="all_users"),
    path("profile/<str:username>/", views.profile_page, name="profile"),
    path("profile/<str:username>/role/<str:group_name>/", views.toggle_role, name="toggle_role"),
]