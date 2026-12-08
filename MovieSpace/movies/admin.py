from django.contrib import admin
from .models import Movie, Review, MovieImage


class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "release_year", "category", "age_rating")
    list_filter = ("category", "age_rating")
    search_fields = ("title",)


class ReviewAdmin(admin.ModelAdmin):
    list_display = ("user", "movie", "score", "created_at")
    list_filter = ("movie", "score")


admin.site.register(Movie, MovieAdmin)
admin.site.register(Review, ReviewAdmin)
admin.site.register(MovieImage)
