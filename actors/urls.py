from django.urls import path

from . import views

app_name = "actors"

urlpatterns = [
    path("", views.all_actors_view, name="all_actors_view"),
    path("new/", views.new_actor_view, name="new_actor_view"),
    path("<int:actor_id>/", views.actor_detail_view, name="actor_detail_view"),
    path("<int:actor_id>/edit/", views.update_actor_view, name="update_actor_view"),
    path("<int:actor_id>/delete/", views.delete_actor_view, name="delete_actor_view"),
]