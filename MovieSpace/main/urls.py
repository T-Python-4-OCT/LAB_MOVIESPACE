from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("theme/toggle/", views.toggle_theme, name="toggle_theme"),
]
