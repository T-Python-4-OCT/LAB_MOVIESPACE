from django.contrib import admin
from accounts.models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "bio", "favorites_count")
    search_fields = ("user__username", "user__first_name", "user__last_name")
    raw_id_fields = ("user",)
    filter_horizontal = ("favorite_movies",)

    @admin.display(description="Favorites")
    def favorites_count(self, obj):
        return obj.favorite_movies.count()
