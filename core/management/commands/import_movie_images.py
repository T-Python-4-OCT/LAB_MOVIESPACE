"""Import your own posters, gallery stills and photos of actors and directors from a folder.

    python manage.py import_movie_images Movie_Galleries

Expected layout (one sub-folder per movie, named "<Title> (<year>)"; every part is optional):

    Movie_Galleries/
        Inception (2010)/
            Poster.jpg                         <- any image whose name starts with "poster"
            Gallery/                           <- the stills for the movie's gallery
                01.jpg  02.jpg ...
            People/                            <- photos of this movie's director and cast
                Director_01_christopher_nolan.jpg
                Actor_01_leonardo_dicaprio.jpg ...
        Actors/                                <- or, for anyone: one photo per person, named after them
            Tom Hanks.jpg
        Directors/
            Christopher Nolan.jpg

Titles are matched with slugify ("Mad Max - Fury Road" finds "Mad Max: Fury Road"), people by name.
A poster replaces the movie's poster. A Gallery folder REPLACES the movie's whole gallery (old files are
removed from media/ by core/signals.py) and `seed_hhmdb` then leaves that gallery alone. People photos are
cropped to a square and replace the current photo.
"""
import io
import re
import unicodedata
from pathlib import Path

from django.core.files import File
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify
from PIL import Image, ImageOps

from actors.models import Actor, Director
from movies.models import Movie, MovieImage

IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".webp"}
FOLDER_NAME = re.compile(r"^(?P<title>.+?)\s*\((?P<year>\d{4})\)$")
PEOPLE_FILE = re.compile(r"^(?P<role>actor|director)_\d+_(?P<name>.+)$", re.IGNORECASE)
AVATAR_SIZE = 600


def images_in(folder):
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_TYPES)


def name_keys(name):
    """Ways a person's name can appear in a file name: 'Zoë Kravitz' -> {'zoe_kravitz', 'zo_kravitz'}."""
    dropped = "".join(c for c in name if ord(c) < 128)  # some tools drop accented letters entirely
    return {slugify(name).replace("-", "_"), slugify(dropped).replace("-", "_")}


def find_person(key, people):
    """Match a file-name key against people; 'george_miller_filmmaker' still finds 'George Miller'."""
    key = slugify(key.replace("_", " ")).replace("-", "_")
    for person in people:
        for k in name_keys(person.name):
            if key == k or key.startswith(k + "_"):
                return person
    return None


def square_photo(path):
    """Square crop, a little above the centre so faces stay in the circle."""
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        side = min(im.size)
        left = (im.width - side) // 2
        top = int((im.height - side) * 0.25)
        im = im.crop((left, top, left + side, top + side)).resize((AVATAR_SIZE, AVATAR_SIZE), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=86, optimize=True)
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = "Import posters, gallery stills and people photos from '<Title> (<year>)' folders."

    def add_arguments(self, parser):
        parser.add_argument("folder", help="Folder with one sub-folder per movie (and/or Actors/, Directors/)")

    def set_photo(self, person, path):
        if person.pk in self.done[type(person)]:
            return  # the same person can appear in several movie folders
        person.avatar.save(f"{slugify(person.name)}.jpg", square_photo(path), save=True)
        self.done[type(person)].add(person.pk)

    @transaction.atomic
    def handle(self, *args, **options):
        root = Path(options["folder"])
        if not root.is_dir():
            raise CommandError(f"Folder not found: {root}")
        movie_root = root / "Movies" if (root / "Movies").is_dir() else root
        self.done = {Actor: set(), Director: set()}

        movies = {(slugify(m.title), m.release_year): m for m in Movie.objects.select_related("director")}
        posters = stills = 0
        for sub in sorted(p for p in movie_root.iterdir() if p.is_dir() and p.name not in ("Actors", "Directors")):
            match = FOLDER_NAME.match(sub.name)
            movie = match and movies.get((slugify(match["title"]), int(match["year"])))
            if not movie:
                self.stdout.write(self.style.WARNING(f"Skipped '{sub.name}': no movie with this title and year."))
                continue
            slug = slugify(movie.title)
            notes = []

            poster = next((p for p in images_in(sub) if p.stem.lower().startswith("poster")), None)
            if poster:
                with poster.open("rb") as f:
                    movie.featured_image.save(f"{slug}-poster{poster.suffix.lower()}", File(f), save=True)
                posters += 1
                notes.append("poster")

            files = images_in(sub / "Gallery")
            if files:
                for old in movie.images.all():
                    old.delete()  # the post_delete signal removes the file
                for n, path in enumerate(files, 1):
                    image = MovieImage(movie=movie)
                    with path.open("rb") as f:
                        image.image.save(f"{slug}-still-{n}{path.suffix.lower()}", File(f), save=True)
                stills += len(files)
                notes.append(f"{len(files)} stills")

            cast = list(movie.cast.all())
            directors = [movie.director] if movie.director else []
            matched, unmatched = 0, []
            for path in images_in(sub / "People"):
                m = PEOPLE_FILE.match(path.stem)
                person = m and find_person(m["name"], directors if m["role"].lower() == "director" else cast)
                if person:
                    self.set_photo(person, path)
                    matched += 1
                else:
                    unmatched.append(path.name)
            if matched:
                notes.append(f"{matched} people photos")
            if unmatched:
                notes.append(f"not matched: {', '.join(unmatched)}")

            self.stdout.write(f"- {movie.title}: {', '.join(notes) if notes else 'nothing to import'}")

        for folder, model in (("Actors", Actor), ("Directors", Director)):
            people = list(model.objects.all())
            for path in images_in(movie_root / folder) or images_in(root / folder):
                person = find_person(path.stem, people)
                if person:
                    self.set_photo(person, path)
                else:
                    self.stdout.write(self.style.WARNING(f"Skipped {folder}/{path.name}: nobody with this name."))

        self.stdout.write(self.style.SUCCESS(
            f"Done — {posters} poster(s), {stills} gallery still(s), {len(self.done[Actor])} actor photo(s), "
            f"{len(self.done[Director])} director photo(s) imported."))
