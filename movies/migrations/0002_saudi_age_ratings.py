from django.db import migrations, models


def apply_saudi_ratings(apps, schema_editor):
    movies = apps.get_model('movies', 'Movie').objects.using(schema_editor.connection.alias)
    # A foreign rating does not establish a Saudi classification.
    movies.update(age_rating='')
    for title, year, rating in CATALOGUE:
        movies.filter(title=title, release_year=year).update(age_rating=rating)


CATALOGUE = (
    ('Interstellar', 2014, 'PG15'),
    ('Inception', 2010, 'PG12'),
    ('The Dark Knight', 2008, 'PG12'),
    ('Oppenheimer', 2023, 'R15'),
    ('Dune: Part Two', 2024, 'R15'),
    ('The Grand Budapest Hotel', 2014, 'R18'),
    ("Harry Potter and the Philosopher's Stone", 2001, 'PG12'),
    ('Sattar', 2022, 'PG12'),
    ('Mandoob (Night Courier)', 2023, 'R15'),
    ('Hobal', 2024, 'PG15'),
)


class Migration(migrations.Migration):
    dependencies = [('movies', '0001_initial')]
    operations = [
        migrations.AlterField(
            model_name='movie',
            name='age_rating',
            field=models.CharField(blank=True, choices=[(code, code) for code in ('G', 'PG', 'PG12', 'PG15', 'R15', 'R18')], max_length=10),
        ),
        migrations.RunPython(apply_saudi_ratings),
    ]
