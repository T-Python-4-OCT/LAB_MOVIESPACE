from django.contrib import admin
from .models import Profile, Bookmark


class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "x_link")
    search_fields = ("user__username",)


class BookmarkAdmin(admin.ModelAdmin):
    list_display = ("user", "movie", "created_at")
    list_filter = ("movie",)


admin.site.register(Profile, ProfileAdmin)
admin.site.register(Bookmark, BookmarkAdmin)
