# Main project URLs.
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from django.contrib import admin

urlpatterns = [
    path("", include("core.urls")),
    path("movies/", include("movies.urls")),
    path("actors/", include("actors.urls")),
    path("accounts/", include("accounts.urls")),
    path("reviews/", include("reviews.urls")),
    path("admin/", admin.site.urls),
]

# Serve uploaded images while developing locally.
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
