"""Create the Editor and Viewer groups (Authorization lab) without touching any existing user or the admin.

Users who signed up before this lab (not staff, not superuser, in no group) are put in Viewer,
because every sign-up is a Viewer from now on.
"""
from django.contrib.auth.management import create_permissions
from django.db import migrations

GROUP_PERMISSIONS = {
    "Editor": ["view_movie", "add_movie", "change_movie"],
    "Viewer": ["view_movie"],
}


def create_groups(apps, schema_editor):
    # Permissions are normally created after all migrations; make sure the movie ones exist now.
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, apps=apps, verbosity=0)
        app_config.models_module = None
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    User = apps.get_model("auth", "User")
    for name, codenames in GROUP_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=name)
        group.permissions.add(*Permission.objects.filter(content_type__app_label="movies", codename__in=codenames))
    viewer = Group.objects.get(name="Viewer")
    for user in User.objects.filter(is_staff=False, is_superuser=False, groups__isnull=True):
        user.groups.add(viewer)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0002_profiles_for_existing_users"),
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
        ("movies", "0001_initial"),
    ]
    operations = [migrations.RunPython(create_groups, migrations.RunPython.noop)]
