from django.urls import path
from . import views

app_name = 'actors'

urlpatterns = [
    path('', views.all_actors, name='all_actors'),
    path('add/', views.add_actor, name='add_actor'),
    path('<int:actor_id>/', views.actor_detail, name='actor_detail'),
    path('<int:actor_id>/edit/', views.edit_actor, name='edit_actor'),
    path('<int:actor_id>/delete/', views.delete_actor, name='delete_actor'),
]