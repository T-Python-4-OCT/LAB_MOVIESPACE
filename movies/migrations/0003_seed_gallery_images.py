from django.db import migrations


GALLERY = {
    "Inception": ["inception-1.jpg"],
    "The Revenant": ["the-revenant-1.jpg"],
    "Titanic": ["titanic-1.jpg", "titanic-2.jpg"],
    "Mad Max: Fury Road": ["mad-max-fury-road-1.jpg"],
    "The Dark Knight": ["the-dark-knight-1.jpg"],
    "Interstellar": ["interstellar-1.jpg"],
    "The Martian": ["the-martian-1.jpg"],
    "The Devil Wears Prada": ["the-devil-wears-prada-1.jpg"],
    "A Quiet Place": ["a-quiet-place-1.jpg"],
    "The Conjuring": ["the-conjuring-1.jpg"],
    "Oppenheimer": ["oppenheimer-1.jpg"],
    "A Nightmare on Elm Street": ["a-nightmare-on-elm-street-1.jpg"],
}


def add_gallery_images(apps, schema_editor):
    Movie = apps.get_model("movies", "Movie")
    MovieImage = apps.get_model("movies", "MovieImage")

    for title, images in GALLERY.items():
        movie = Movie.objects.filter(title=title).first()
        if movie is None:
            continue
        for file_name in images:
            MovieImage.objects.get_or_create(movie=movie, image=f"gallery/{file_name}")


def remove_gallery_images(apps, schema_editor):
    MovieImage = apps.get_model("movies", "MovieImage")
    paths = [f"gallery/{name}" for images in GALLERY.values() for name in images]
    MovieImage.objects.filter(image__in=paths).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("movies", "0002_seed_movies_and_actors"),
    ]

    operations = [
        migrations.RunPython(add_gallery_images, remove_gallery_images),
    ]
