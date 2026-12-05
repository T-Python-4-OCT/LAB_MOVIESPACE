from django.contrib import admin
from .models import MovieImage


@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):

    list_display = ('id', 'movie', 'image')

    list_filter = ('movie',)

    search_fields = ('movie__title',)