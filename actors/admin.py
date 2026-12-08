from django.contrib import admin

from .forms import ActorForm
from .models import Actor


@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    form = ActorForm
    search_fields = ('name',)
