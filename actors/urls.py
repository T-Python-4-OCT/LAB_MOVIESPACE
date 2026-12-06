from django.urls import path

from . import views

app_name = "actors"

urlpatterns = [
    path("all/", views.all_actors_view, name="all_actors_view"),
    path("new/", views.add_actor_view, name="add_actor_view"),
    path("<int:actor_id>/detail/", views.actor_detail_view, name="actor_detail_view"),
    path("<int:actor_id>/update/", views.update_actor_view, name="update_actor_view"),
    path("<int:actor_id>/delete/", views.delete_actor_view, name="delete_actor_view"),
]
