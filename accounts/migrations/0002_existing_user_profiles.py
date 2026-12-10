from django.conf import settings
from django.db import migrations


def create_existing_profiles(apps, schema_editor):
    app_label, model_name = settings.AUTH_USER_MODEL.split(".")
    User = apps.get_model(app_label, model_name)
    Profile = apps.get_model("accounts", "Profile")
    database = schema_editor.connection.alias
    for user_id in User.objects.using(database).values_list("pk", flat=True).iterator():
        Profile.objects.using(database).get_or_create(user_id=user_id)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]
    operations = [migrations.RunPython(create_existing_profiles, migrations.RunPython.noop)]
