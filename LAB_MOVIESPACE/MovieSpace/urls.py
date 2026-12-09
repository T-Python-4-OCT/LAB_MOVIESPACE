from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static

from MovieSpace.main import views as main_views


urlpatterns = [

    path('admin/', admin.site.urls),

    path('', main_views.home, name='home'),

    path('movies/', include('MovieSpace.movies.urls')),

    path('actors/', include('MovieSpace.actors.urls')),
    
    path('accounts/', include('MovieSpace.accounts.urls')),

]


# Serve uploaded media files during development

if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )