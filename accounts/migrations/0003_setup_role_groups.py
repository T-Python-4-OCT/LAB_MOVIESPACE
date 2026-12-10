from django.db import migrations


ROLE_PERMISSIONS = {
    "Editors": [
        ("movies", "movie", "view_movie"),
        ("movies", "movie", "add_movie"),
        ("movies", "movie", "change_movie"),
        ("movies", "movie", "delete_movie"),
        ("actors", "actor", "view_actor"),
        ("actors", "actor", "add_actor"),
        ("actors", "actor", "change_actor"),
        ("actors", "actor", "delete_actor"),
    ],
    "Moderators": [
        ("reviews", "review", "view_review"),
        ("reviews", "review", "delete_review"),
    ],
}


def create_role_groups(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    ContentType = apps.get_model("contenttypes", "ContentType")
    database = schema_editor.connection.alias

    for group_name, permission_specs in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.using(database).get_or_create(name=group_name)
        permissions = []

        for app_label, model_name, codename in permission_specs:
            content_type, _ = ContentType.objects.using(database).get_or_create(
                app_label=app_label,
                model=model_name,
            )
            action = codename.split("_", 1)[0]
            permission, _ = Permission.objects.using(database).get_or_create(
                content_type_id=content_type.pk,
                codename=codename,
                defaults={
                    "name": f"Can {action} {model_name}",
                },
            )
            permissions.append(permission)

        group.permissions.set(permissions)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0002_bookmark"),
        ("actors", "0002_rename_avatar_upload_avatar"),
        ("reviews", "0002_review_user"),
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [
        migrations.RunPython(create_role_groups, migrations.RunPython.noop),
    ]
