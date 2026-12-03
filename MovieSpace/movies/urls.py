from django.urls import path
from . import views


urlpatterns = [
    path('', views.all_movies, name='all_movies'),
    path('add/', views.add_movie, name='add_movie'),

]