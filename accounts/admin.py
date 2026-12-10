from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    fields = ("avatar", "bio", "location", "favorite_category")


admin.site.unregister(User)


@admin.register(User)
class UserWithProfileAdmin(UserAdmin):
    """Django's own user admin (add users, choose Groups, tick single User permissions) + the profile.

    The list shows each user's groups so the admin sees at a glance who is in Editors, Moderators or Viewer;
    the "By group" filter on the right comes with Django's UserAdmin.
    """
    inlines = [ProfileInline]
    list_display = ("username", "email", "account_groups", "is_staff", "is_superuser", "last_login")

    @admin.display(description="Groups")
    def account_groups(self, obj):
        return ", ".join(obj.groups.values_list("name", flat=True)) or "—"
