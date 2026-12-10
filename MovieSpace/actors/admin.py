from django.contrib import admin
from django.utils.html import format_html
from .models import Actor


@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'avatar_preview',
        'name',
    ]
    search_fields = ['name']
    ordering = ['name']
    list_per_page = 15
    @admin.display(description='Photo')
    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html(
                '<img src="{}" style="width:60px;height:60px;object-fit:cover;border-radius:50%;">',
                obj.avatar.url
            )
        return 'No image'
