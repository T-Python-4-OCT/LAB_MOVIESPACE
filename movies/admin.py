from django.contrib import admin
from .models import Movie, Review, FeaturedMovie


class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "release_year", "category", "age_rating")
    list_filter = ("category", "age_rating")
    search_fields = ("title",)
    filter_horizontal = ("cast",)


class ReviewAdmin(admin.ModelAdmin):
    list_display = ("movie", "user", "score", "created_at")
    list_filter = ("score",)


admin.site.register(Movie, MovieAdmin)
admin.site.register(Review, ReviewAdmin)
admin.site.register(FeaturedMovie)