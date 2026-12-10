"""Lab update: the "Editor" group becomes "Editors" (movies + actors: view/add/change/delete)
and a new "Moderators" group can delete reviews (no change_review, so no editing).

Nothing else is touched: the Admin account, the Viewer group, users and all data stay as they are.
Users who were in "Editor" stay in the same group (it is renamed, not recreated).
"""
from django.contrib.auth.management import create_permissions
from django.db import migrations
from django.db.models import Q

EDITORS = ["movies.view_movie", "movies.add_movie", "movies.change_movie", "movies.delete_movie",
           "actors.view_actor", "actors.add_actor", "actors.change_actor", "actors.delete_actor"]
MODERATORS = ["reviews.delete_review"]
OLD_EDITOR = ["movies.view_movie", "movies.add_movie", "movies.change_movie"]


def perms(Permission, names):
    query = Q(pk__in=[])
    for name in names:
        app_label, codename = name.split(".")
        query |= Q(content_type__app_label=app_label, codename=codename)
    return Permission.objects.filter(query)


def forwards(apps, schema_editor):
    # Permissions are normally created after all migrations; make sure the actor/review ones exist now.
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, apps=apps, verbosity=0)
        app_config.models_module = None
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")

    editors = Group.objects.filter(name="Editors").first()
    if editors is None:
        editors = Group.objects.filter(name="Editor").first() or Group(name="Editor")
        editors.name = "Editors"  # rename: the old Editor members keep their group
        editors.save()
    editors.permissions.set(perms(Permission, EDITORS))

    moderators, _ = Group.objects.get_or_create(name="Moderators")
    moderators.permissions.set(perms(Permission, MODERATORS))


def backwards(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    Group.objects.filter(name="Moderators").delete()
    editors = Group.objects.filter(name="Editors").first()
    if editors and not Group.objects.filter(name="Editor").exists():
        editors.name = "Editor"
        editors.save()
        editors.permissions.set(perms(Permission, OLD_EDITOR))


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0003_editor_viewer_groups"),
        ("actors", "0001_initial"),
        ("reviews", "0002_review_user"),
    ]
    operations = [migrations.RunPython(forwards, backwards)]
