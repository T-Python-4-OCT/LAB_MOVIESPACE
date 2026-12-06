from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [path('', include('main.urls')), path('movies/', include('movies.urls')), path('actors/', include('actors.urls'))] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
