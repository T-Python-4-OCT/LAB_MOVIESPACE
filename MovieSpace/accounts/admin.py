from django.contrib import admin

from .models import Bookmark, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "imdb_url")
    search_fields = ("user__username", "user__email", "about")


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ("user", "movie", "created_at")
    search_fields = ("user__username", "user__email", "movie__title")
    list_filter = ("created_at",)
