from django.contrib import admin
from .models import Movie, MovieCredit, MovieImage


class MovieImageInline(admin.TabularInline):
    model = MovieImage
    extra = 1


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    inlines = [MovieImageInline]


admin.site.register(MovieCredit)
admin.site.register(MovieImage)
