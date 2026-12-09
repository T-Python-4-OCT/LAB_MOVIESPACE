from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("movie", "user", "score", "created_at")
    list_filter = ("score", "movie")
    search_fields = ("text", "user__username")
    raw_id_fields = ("user",)
