from django.contrib import admin
from .models import Actor


# Register your models here.



class ActorAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


admin.site.register(Actor, ActorAdmin)