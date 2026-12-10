from django.urls import path

from . import views

app_name = "actors"

urlpatterns = [
    path("", views.actor_list_view, name="actor_list"),
    path("add/", views.actor_create_view, name="actor_create"),
    path("<int:actor_id>/", views.actor_detail_view, name="actor_detail"),
    path("<int:actor_id>/edit/", views.actor_update_view, name="actor_update"),
    path("<int:actor_id>/delete/", views.actor_delete_view, name="actor_delete"),
]
