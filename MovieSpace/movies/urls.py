from django.urls import path
from . import views


app_name = 'movies'


urlpatterns = [
    path('', views.list_view, name='list'),
    path('add/', views.add_view, name='add'),
    path('<int:pk>/', views.detail_view, name='detail'),
    path('<int:pk>/reviews/<int:review_pk>/delete/', views.delete_review_view, name='delete_review'),
    path('<int:pk>/favorite/', views.favorite_view, name='favorite'),
    path('<int:pk>/edit/', views.edit_view, name='edit'),
    path('<int:pk>/delete/', views.delete_view, name='delete'),
    path(
        '<int:pk>/gallery/<int:image_pk>/remove/',
        views.remove_image_view,
        name='remove_image'
    ),
]
