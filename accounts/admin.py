from django.contrib import admin
from .models import Bookmark, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "city", "birth_date")
    search_fields = ("user__username", "user__email", "city")


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ("profile", "movie", "created_at")
    list_select_related = ("profile__user", "movie")
