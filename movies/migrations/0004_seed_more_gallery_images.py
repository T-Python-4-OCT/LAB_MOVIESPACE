from django.db import migrations


GALLERY = {
    "Inception": ["inception-2.jpg", "inception-3.jpg"],
    "The Revenant": ["the-revenant-2.jpg", "the-revenant-3.jpg"],
    "Titanic": ["titanic-3.jpg"],
    "Mad Max: Fury Road": ["mad-max-fury-road-2.jpg", "mad-max-fury-road-3.jpg"],
    "The Dark Knight": ["the-dark-knight-2.jpg", "the-dark-knight-3.jpg"],
    "Interstellar": ["interstellar-2.jpg", "interstellar-3.jpg"],
    "The Martian": ["the-martian-2.jpg", "the-martian-3.jpg"],
    "The Devil Wears Prada": ["the-devil-wears-prada-2.jpg", "the-devil-wears-prada-3.jpg"],
    "A Quiet Place": ["a-quiet-place-2.jpg", "a-quiet-place-3.jpg"],
    "The Conjuring": ["the-conjuring-2.jpg", "the-conjuring-3.jpg"],
    "Oppenheimer": ["oppenheimer-2.jpg", "oppenheimer-3.jpg"],
    "A Nightmare on Elm Street": ["a-nightmare-on-elm-street-2.jpg", "a-nightmare-on-elm-street-3.jpg"],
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
        ("movies", "0003_seed_gallery_images"),
    ]

    operations = [
        migrations.RunPython(add_gallery_images, remove_gallery_images),
    ]
