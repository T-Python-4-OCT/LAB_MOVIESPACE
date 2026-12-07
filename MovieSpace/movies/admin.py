from django.contrib import admin
from .models import Movie, Review, MovieImage


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "release_year", "category", "age_rating")
    list_filter = ("category", "age_rating")
    search_fields = ("title",)
    filter_horizontal = ("cast",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("movie", "score", "created_at")


@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):
    list_display = ("id", "movie")