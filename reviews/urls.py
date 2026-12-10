from django.urls import path
from . import views

app_name = "reviews"
urlpatterns = [
    path("", views.review_list, name="list"),
    path("<int:pk>/add/", views.review_add, name="add"),
    path("<int:pk>/delete/", views.review_delete, name="delete"),
]
