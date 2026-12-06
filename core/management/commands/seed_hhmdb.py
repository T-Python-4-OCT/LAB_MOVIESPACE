"""Load H&HMDb's sample data: 14 well-known movies, their actors and directors, gallery images and reviews.

    python manage.py seed_hhmdb            # add the sample data (safe to run again — no duplicates)
    python manage.py seed_hhmdb --reset    # delete ALL movies, actors, directors and reviews first

The movie data lives in core/famous_movies.py (real titles, years, directors and cast). The images in
core/seed_assets/ are NOT the official posters or stills: they are free Pexels photos (see CREDITS.md), and
the posters were composed from them for this project. Real people are added without photos — use
`import_movie_images` to add your own photos of them, and your own posters and stills.
"""
import re
from datetime import timedelta
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from actors.models import Actor, Director
from core.famous_movies import FAMOUS_ACTORS, FAMOUS_DIRECTORS, FAMOUS_MOVIES, FAMOUS_REVIEWS
from movies.models import Movie, MovieImage
from reviews.models import Review

ASSETS = Path(__file__).resolve().parents[2] / "seed_assets"


class Command(BaseCommand):
    help = "Load H&HMDb sample movies, actors, directors, gallery images and reviews (no duplicates)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete all existing H&HMDb data first.")

    @staticmethod
    def stem(name):
        """'movies/gallery/orbit-3_AbC1234.jpg' -> 'orbit-3' (Django may add a random suffix on name clashes)."""
        return re.sub(r"_[A-Za-z0-9]{7}$", "", Path(name).stem)

    @staticmethod
    def order(path):
        """Sort 'orbit-2.jpg' before 'orbit-10.jpg'."""
        return int(path.stem.rsplit("-", 1)[1])

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            Review.objects.all().delete()
            Movie.objects.all().delete()  # gallery images go with them (CASCADE)
            Actor.objects.all().delete()
            Director.objects.all().delete()
            self.stdout.write(self.style.WARNING("Existing H&HMDb data deleted."))

        # real people: no photo here (the site shows their initial) — add photos with import_movie_images
        directors = {name: Director.objects.get_or_create(name=name, defaults={"bio": bio})[0]
                     for name, bio in FAMOUS_DIRECTORS}
        actors = {name: Actor.objects.get_or_create(name=name, defaults={"bio": bio})[0]
                  for name, bio in FAMOUS_ACTORS}

        new_movies = new_images = new_reviews = 0
        now = timezone.now()
        for title, slug, year, category, age, director, cast, description in FAMOUS_MOVIES:
            movie = Movie.objects.filter(title=title).first()
            if movie is None:
                movie = Movie(title=title, release_year=year, category=category, age_rating=age,
                              description=description, director=directors[director])
                with (ASSETS / "posters" / f"{slug}.jpg").open("rb") as f:
                    movie.featured_image.save(f"{slug}.jpg", File(f), save=False)
                movie.save()
                new_movies += 1
            if movie.director_id is None:
                movie.director = directors[director]
                movie.save(update_fields=["director"])
            movie.cast.add(*[actors[n] for n in cast])

            # add every gallery file this movie doesn't have yet (so new stills reach older databases too)
            # (a gallery you replaced yourself — e.g. with import_movie_images — is left alone)
            files = sorted((ASSETS / "gallery").glob(f"{slug}-*.jpg"), key=self.order)
            have = {self.stem(name) for name in movie.images.values_list("image", flat=True)}
            if have - {p.stem for p in files}:
                files = []
            for path in files:
                if path.stem in have:
                    continue
                image = MovieImage(movie=movie)
                with path.open("rb") as f:
                    image.image.save(path.name, File(f), save=True)
                new_images += 1

            if not movie.reviews.exists():
                for hours, score, text in FAMOUS_REVIEWS.get(slug, []):
                    review = Review.objects.create(movie=movie, score=score, text=text)
                    Review.objects.filter(pk=review.pk).update(created_at=now - timedelta(hours=hours))
                    new_reviews += 1

        self.stdout.write(self.style.SUCCESS(
            f"H&HMDb sample data ready — {new_movies} new movie(s), {new_images} gallery image(s), {new_reviews} review(s). "
            f"Totals: {Movie.objects.count()} movies, {Actor.objects.count()} actors, {Director.objects.count()} directors, "
            f"{MovieImage.objects.count()} gallery images, {Review.objects.count()} reviews."))
