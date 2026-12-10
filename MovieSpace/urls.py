 
from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

from main.views import page_not_found, permission_denied


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("main.urls")),
    path("movies/", include("movies.urls")),
    path("actors/", include("actors.urls")),
    path("users/", include("users.urls")),
]


handler404 = "main.views.page_not_found"
handler403 = "main.views.permission_denied"


if settings.DEBUG:
    urlpatterns += [
        path(
            "test-404/",
            lambda request: page_not_found(request, None),
        ),
        path(
            "test-403/",
            lambda request: permission_denied(request, None),
        ),
    ]


if settings.DEBUG or settings.ALLOWED_HOSTS == ["127.0.0.1", "localhost"]:
    urlpatterns += [
        re_path(
            r"^media/(?P<path>.*)$",
            serve,
            {"document_root": settings.MEDIA_ROOT},
        ),
    ]

urlpatterns += [path("account/", include("profiles.urls"))]
