from django.urls import path
from . import views

app_name = 'actors'

urlpatterns = [
    path('', views.actor_list, name='list'),
    path('add/', views.actor_add, name='add'),
    path('<int:actor_id>/', views.actor_detail, name='detail'),
    path('<int:actor_id>/edit/', views.actor_edit, name='edit'),
    path('<int:actor_id>/delete/', views.actor_delete, name='delete'),
]