from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_backfill_profiles")]

    operations = [
        migrations.AddField(
            model_name="profile",
            name="bookmarked_movies",
            field=models.ManyToManyField(
                blank=True,
                help_text="Movies saved to watch later (independent of Favorites).",
                related_name="bookmarked_by_profiles",
                to="movies.movie",
            ),
        ),
    ]
