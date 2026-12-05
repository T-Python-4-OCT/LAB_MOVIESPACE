# Main project URLs.
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("", include("core.urls")),
    path("movies/", include("movies.urls")),
    path("actors/", include("actors.urls")),
]

# Serve uploaded images while developing locally.
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )