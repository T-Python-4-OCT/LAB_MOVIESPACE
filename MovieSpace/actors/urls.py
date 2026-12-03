from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_actor, name='add_actor'),
    path('', views.all_actors, name='all_actors'),
      path('<int:actor_id>/', views.actor_detail, name='actor_detail'),
]