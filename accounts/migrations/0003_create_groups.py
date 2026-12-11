from django.contrib.auth.management import create_permissions
from django.db import migrations

# Group name -> list of (app_label, codename) permissions it gets
GROUPS = {
    # Editors manage movies and actors: read, add, change and delete
    'Editors': [
        ('movies', 'view_movie'), ('movies', 'add_movie'), ('movies', 'change_movie'), ('movies', 'delete_movie'),
        ('actors', 'view_actor'), ('actors', 'add_actor'), ('actors', 'change_actor'), ('actors', 'delete_actor'),
    ],
    # Moderators can read and delete reviews, but never change them
    'Moderators': [
        ('movies', 'view_review'), ('movies', 'delete_review'),
    ],
}


def create_groups(apps, schema_editor):
    # Django normally creates permissions AFTER all migrations finish.
    # We need them now, so we ask Django to create them first.
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, verbosity=0)
        app_config.models_module = None

    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    for name, perms in GROUPS.items():
        group, _ = Group.objects.get_or_create(name=name)
        group.permissions.set([
            Permission.objects.get(content_type__app_label=app, codename=codename)
            for app, codename in perms
        ])


def delete_groups(apps, schema_editor):
    apps.get_model('auth', 'Group').objects.filter(name__in=GROUPS).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0002_create_missing_profiles'),
        ('movies', '0002_review_user'),
        ('actors', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contenttypes', '0002_remove_content_type_name'),
    ]

    operations = [
        migrations.RunPython(create_groups, delete_groups),
    ]
