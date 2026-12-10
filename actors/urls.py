
from django.urls import path

from . import views


app_name = "actors"

urlpatterns = [
    path("", views.actor_list, name="list"),
    path("new/", views.actor_create, name="create"),
    path("<int:actor_id>/", views.actor_detail, name="detail"),
    path("<int:actor_id>/edit/", views.actor_update, name="update"),
    path("<int:actor_id>/delete/", views.actor_delete, name="delete"),
]
