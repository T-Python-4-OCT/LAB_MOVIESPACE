from django.contrib import admin
from django.utils.html import format_html
from .models import Movie, MovieImage, Review


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    def get_exclude(self, request, obj=None):
        if not request.user.is_superuser:
            return ['liked_by']
        return super().get_exclude(request, obj)

    list_display = [
        'id',
        'poster_preview',
        'title',
        'release_year',
        'category',
        'age_rating',
    ]
    list_filter = [
        'category',
        'release_year',
        'age_rating',
    ]
    search_fields = ['title']
    list_per_page = 20
    @admin.display(description='Poster')
    def poster_preview(self, obj):
        if obj.featured_image:
            return format_html(
                '<img src="{}" style="width:60px;height:90px;object-fit:cover;border-radius:6px;">',
                obj.featured_image.url
            )
        return 'No image'


@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'image_preview',
        'movie',
        'image',
    ]
    list_filter = ['movie']
    search_fields = [
        'movie__title',
        'image',
    ]
    ordering = ['-id']
    list_per_page = 15
    @admin.display(description='Preview')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width:160px;height:90px;object-fit:cover;border-radius:6px;">',
                obj.image.url
            )
        return 'No image'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'movie',
        'reviewer',
        'text',
        'score',
        'created_at',
    ]
    list_filter = [
        'score',
        'created_at',
        'movie',
    ]
    search_fields = [
        'movie__title',
        'user__username',
        'text',
    ]
    list_select_related = [
        'movie',
        'user',
    ]
    ordering = ['-created_at']
    list_per_page = 20
    readonly_fields = ['user']
    @admin.display(
        description='Username',
        ordering='user__username'
    )
    def reviewer(self, obj):
        if obj.user:
            return obj.user.username
        return 'Anonymous'

    def save_model(self, request, obj, form, change):
        if not change:
            obj.user = request.user
        super().save_model(request, obj, form, change)
