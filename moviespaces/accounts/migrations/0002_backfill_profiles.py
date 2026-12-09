from django.conf import settings
from django.db import migrations


def create_existing_profiles(apps, schema_editor):
    Profile = apps.get_model("accounts", "Profile")
    app_label, model_name = settings.AUTH_USER_MODEL.split(".")
    User = apps.get_model(app_label, model_name)
    db = schema_editor.connection.alias
    existing = set(Profile.objects.using(db).values_list("user_id", flat=True))
    Profile.objects.using(db).bulk_create(
        [Profile(user_id=pk) for pk in User.objects.using(db).values_list("pk", flat=True).iterator() if pk not in existing],
        ignore_conflicts=True,
    )


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]
    operations = [migrations.RunPython(create_existing_profiles, migrations.RunPython.noop)]
