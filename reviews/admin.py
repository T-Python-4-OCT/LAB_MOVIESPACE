from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("movie", "score", "created_at")
    list_filter = ("score", "movie")
    search_fields = ("text",)
