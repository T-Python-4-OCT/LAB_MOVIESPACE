from django.contrib import admin

from .models import Movie, MovieImage


class MovieImageInline(admin.TabularInline):
    model = MovieImage
    extra = 1


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "release_year", "category", "age_rating", "director")
    list_filter = ("category", "age_rating", "release_year")
    search_fields = ("title", "description")
    filter_horizontal = ("cast",)
    inlines = [MovieImageInline]


@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):
    list_display = ("id", "movie", "uploaded_at")
    list_filter = ("movie",)
