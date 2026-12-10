from django.contrib import admin

from .models import Movie, MovieCategory, MovieImage, Review


class MovieCategoryInline(admin.TabularInline):
    model = MovieCategory
    extra = 0


class MovieImageInline(admin.TabularInline):
    model = MovieImage
    extra = 0


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "release_year", "age_rating", "rating")
    list_filter = ("age_rating", "release_year")
    search_fields = ("title", "description")
    inlines = (MovieCategoryInline, MovieImageInline)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("movie", "author", "score", "created_at")
    list_filter = ("score", "created_at")
    search_fields = ("movie__title", "author__email", "text")


@admin.register(MovieCategory)
class MovieCategoryAdmin(admin.ModelAdmin):
    list_display = ("movie", "category")
    list_filter = ("category",)
    search_fields = ("movie__title",)


@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):
    list_display = ("movie", "image")
