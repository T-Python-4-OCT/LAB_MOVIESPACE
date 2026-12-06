from django.contrib import admin
from django.db.models import Count

from .models import Actor


@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    list_display = ["name", "birth_date", "movies_count"]
    search_fields = ["name"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_movies_count=Count("movies"))

    @admin.display(description="Movies", ordering="_movies_count")
    def movies_count(self, actor):
        return actor._movies_count
