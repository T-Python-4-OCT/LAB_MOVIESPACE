"""H&HMDb URL configuration.

/            -> core     (home page)
/movies/     -> movies   (list, detail, add, edit, delete, gallery)
/actors/     -> actors   (list, detail, add, edit, delete, directors)
/reviews/    -> reviews  (add a review to a movie — signed-in users only)
/accounts/   -> accounts (sign up, log in, log out)
/admin/      -> Django admin
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('', include('core.urls')),
    path('movies/', include('movies.urls')),
    path('actors/', include('actors.urls')),
    path('reviews/', include('reviews.urls')),
    path('accounts/', include('accounts.urls')),
    path('admin/', admin.site.urls),
]

# Serve uploaded media files while developing locally (DEBUG=True)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = 'core.views.page_not_found'
