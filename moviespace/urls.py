from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("i18n/", include("django.conf.urls.i18n")),  # set_language view for the language switcher
    path("", include("main.urls")),
    path("movies/", include("movies.urls")),
    path("actors/", include("actors.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "MovieSpace Admin"
admin.site.site_title = "MovieSpace Admin"
admin.site.index_title = "Database"
