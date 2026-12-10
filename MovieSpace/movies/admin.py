from django.contrib import admin

from .models import Movie, MovieImage, Review


class MovieImageInline(admin.TabularInline):
    model = MovieImage
    extra = 1


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "release_year", "category", "age_rating"]
    list_filter = ["category", "age_rating"]
    search_fields = ["title"]
    filter_horizontal = ["cast"]
    inlines = [MovieImageInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["movie", "user", "score", "created_at"]
    list_filter = ["score"]
