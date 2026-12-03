from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("movies.urls")),
    path("actors/", include("actors.urls")),
    path("reviews/", include("reviews.urls")),
]