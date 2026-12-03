from django.contrib import admin

# Register your models here.

from .models import Movie, MovieImage

admin.site.register(Movie)
admin.site.register(MovieImage)