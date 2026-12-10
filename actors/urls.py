from django.urls import path
from . import views

app_name = "actors"

urlpatterns = [
    path("", views.all_actors, name="all_actors"),
    path("new/", views.add_actor, name="add_actor"),
    path("<int:actor_id>/", views.actor_detail, name="actor_detail"),
    path("<int:actor_id>/edit/", views.update_actor, name="update_actor"),
    path("<int:actor_id>/delete/", views.delete_actor, name="delete_actor"),
]