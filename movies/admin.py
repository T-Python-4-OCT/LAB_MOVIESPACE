from django.contrib import admin
from django.db.models import Avg, Count

from .models import Casting, Movie, MovieImage, Review


class CastingInline(admin.TabularInline):
    model = Casting
    extra = 1
    autocomplete_fields = ["actor"]


class MovieImageInline(admin.TabularInline):
    model = MovieImage
    extra = 1


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    fields = ["score", "name", "title", "text", "created_at"]
    readonly_fields = ["created_at"]


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "release_year", "category", "age_rating", "director", "likes", "avg_score", "reviews_count"]
    list_filter = ["category", "age_rating"]
    search_fields = ["title", "director"]
    inlines = [CastingInline, MovieImageInline, ReviewInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_avg=Avg("reviews__score"), _count=Count("reviews"))

    @admin.display(description="Avg score", ordering="_avg")
    def avg_score(self, movie):
        return round(movie._avg, 1) if movie._avg else "—"

    @admin.display(description="Reviews", ordering="_count")
    def reviews_count(self, movie):
        return movie._count


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["movie", "score", "name", "title", "created_at"]
    list_filter = ["score"]
    search_fields = ["movie__title", "name", "title", "text"]


@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):
    list_display = ["movie", "image"]
    search_fields = ["movie__title"]


@admin.register(Casting)
class CastingAdmin(admin.ModelAdmin):
    list_display = ["movie", "actor", "billing_order"]
    search_fields = ["movie__title", "actor__name"]
