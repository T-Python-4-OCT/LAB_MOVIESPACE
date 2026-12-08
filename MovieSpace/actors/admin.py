from django.contrib import admin
from .models import Actor


class ActorAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


admin.site.register(Actor, ActorAdmin)
