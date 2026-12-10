from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("actors", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="actor",
            old_name="avatar_upload",
            new_name="avatar",
        ),
    ]
