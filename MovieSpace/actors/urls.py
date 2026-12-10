
from django.urls import path
from . import views

urlpatterns = [
    path('manage/actors/', views.manage_actors, name='manage_actors'),

    path('manage/actors/add/', views.add_actor, name='add_actor'),

    path('manage/actors/<int:actor_id>/edit/', views.edit_actor, name='edit_actor'),

    path('manage/actors/<int:actor_id>/delete/', views.delete_actor, name='delete_actor'),

    path('actors/<int:actor_id>/', views.actor_detail, name='actor_detail'),

    path('actors/', views.all_actors, name='all_actors'),
]
