from django.contrib import admin
from .models import Movie, Review, MovieImage

admin.site.register(Movie)
admin.site.register(MovieImage)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('movie', 'user', 'score', 'created_at')
    list_filter = ('score',)
