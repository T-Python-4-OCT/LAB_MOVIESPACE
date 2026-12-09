from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = [
        'user',
        'city',
        'birth_date'
    ]

    search_fields = [
        'user__username',
        'user__first_name',
        'user__last_name',
        'user__email',
        'city'
    ]

    list_filter = [
        'city',
        'birth_date'
    ]