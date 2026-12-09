from django.urls import path
from . import views

app_name = "actors"

urlpatterns = [
    path("", views.actor_list_view, name="actor_list"),
    path("<int:actor_id>/", views.actor_detail_view, name="actor_detail"),
    path("add/", views.actor_add_view, name="actor_add"),
    path("<int:actor_id>/edit/", views.actor_edit_view, name="actor_edit"),
    path("<int:actor_id>/delete/", views.actor_delete_view, name="actor_delete"),
]