from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'favorite_movie']
    # The role lives on the user (its groups), so we filter through user__groups
    list_filter = ['user__groups', 'user__is_superuser']
    search_fields = ['user__username']

    @admin.display(description='Role')
    def role(self, profile):
        """Show the user's role: Admin, the names of their groups, or User."""
        if profile.user.is_superuser:
            return 'Admin'
        groups = ', '.join(group.name for group in profile.user.groups.all())
        return groups or 'User'

    def get_queryset(self, request):
        # Load users and their groups in a few queries instead of one per row
        return super().get_queryset(request).select_related('user', 'favorite_movie').prefetch_related('user__groups')
