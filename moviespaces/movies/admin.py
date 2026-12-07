from django.contrib import admin

from movies.models import Movie, MovieImage, Review


class MovieImageInline(admin.TabularInline):
    model = MovieImage
    extra = 1


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "release_year", "category", "age_rating"]
    list_filter = ["category", "age_rating"]
    search_fields = ["title"]
    filter_horizontal = ["cast"]
    inlines = [MovieImageInline, ReviewInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["movie", "score", "created_at"]
    list_filter = ["score"]


@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):
    list_display = ["movie", "image"]
    list_filter = ["movie"]
