from django.contrib import admin
from .models import Movie, Review, MovieImage


# Movies
@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'release_year',
        'category',
        'age_rating'
    )

    list_filter = ('category', 'age_rating', 'release_year')

    search_fields = ('title',)


# Reviews
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'movie',
        'score',
        'comment',
        'created_at'
    )

    list_filter = ('score', 'created_at')

    search_fields = ('movie__title', 'text')

    @admin.display(description='Comment')
    def comment(self, obj):

        if obj.text and obj.text.strip():
            return obj.text

        return "Rating only"


# Movie Images
@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):

    list_display = ('id', 'movie', 'image')

    list_filter = ('movie',)

    search_fields = ('movie__title',)