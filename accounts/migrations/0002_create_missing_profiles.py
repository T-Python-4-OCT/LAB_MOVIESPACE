from django.db import migrations


def create_missing_profiles(apps, schema_editor):
    """Users who signed up before profiles existed get an empty profile."""
    User = apps.get_model('auth', 'User')
    Profile = apps.get_model('accounts', 'Profile')
    for user in User.objects.filter(profile__isnull=True):
        Profile.objects.create(user=user)


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        # The second function runs on "migrate backwards": nothing to undo
        migrations.RunPython(create_missing_profiles, migrations.RunPython.noop),
    ]
