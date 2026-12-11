from django.urls import path

from . import views


app_name = "reviews"

urlpatterns = [
    path("<int:review_id>/delete/", views.review_delete, name="review_delete"),
]
