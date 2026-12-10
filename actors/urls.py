from django.urls import path
from . import views

urlpatterns = [
    path("", views.all_actors, name="all_actors"),
    path("add/", views.actor_create, name="actor_create"),
    path("<int:actor_id>/", views.actor_detail, name="actor_detail"),
    path("<int:actor_id>/edit/", views.actor_update, name="actor_update"),
    path("<int:actor_id>/delete/", views.actor_delete, name="actor_delete"),

]