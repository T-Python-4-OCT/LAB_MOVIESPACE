import gzip
import io
import urllib.request
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError

from movies.models import Movie

RATINGS_URL = "https://datasets.imdbws.com/title.ratings.tsv.gz"


class Command(BaseCommand):
    help = "Update the IMDb rating of every movie that has an IMDb ID."

    def handle(self, *args, **options):
        movies = {m.imdb_id: m for m in Movie.objects.exclude(imdb_id="")}
        if not movies:
            self.stdout.write(self.style.WARNING("No movie has an IMDb ID yet. Add one on the Edit Movie page."))
            return

        self.stdout.write("Downloading IMDb ratings...")
        ratings = {}
        try:
            request = urllib.request.Request(RATINGS_URL, headers={"User-Agent": "MovieSpace"})
            with urllib.request.urlopen(request, timeout=60) as response:
                with gzip.GzipFile(fileobj=response) as data:
                    for line in io.TextIOWrapper(data, encoding="utf-8"):
                        imdb_id, rating, _votes = line.rstrip("\n").split("\t")
                        if imdb_id in movies:
                            ratings[imdb_id] = Decimal(rating)
                            if len(ratings) == len(movies):
                                break
        except OSError as error:
            raise CommandError(f"Could not download the IMDb ratings: {error}")

        for imdb_id, movie in movies.items():
            new = ratings.get(imdb_id)
            if new is None:
                self.stdout.write(self.style.WARNING(f"  {movie.title}: {imdb_id} was not found on IMDb"))
                continue
            old = movie.imdb_rating
            if old != new:
                movie.imdb_rating = new
                movie.save(update_fields=["imdb_rating"])
            change = "" if old == new else f"  (was {old})"
            self.stdout.write(f"  {movie.title}: {new}{change}")

        self.stdout.write(self.style.SUCCESS(f"Updated {len(ratings)} of {len(movies)} movies."))
