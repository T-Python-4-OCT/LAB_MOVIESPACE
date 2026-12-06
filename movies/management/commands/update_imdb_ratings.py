"""Import an official IMDb ratings snapshot for known catalog titles."""

import csv
import gzip
import io
from decimal import Decimal
from urllib.request import Request, urlopen

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from movies.models import Movie

TITLE_IDS = {
    "Interstellar": "tt0816692",
    "Inception": "tt1375666",
    "The Dark Knight": "tt0468569",
    "Oppenheimer": "tt15398776",
    "Dune": "tt1160419",
    "A Quiet Place": "tt6644200",
    "The Martian": "tt3659388",
    "Knives Out": "tt8946378",
    "La La Land": "tt3783958",
    "Mad Max: Fury Road": "tt1392190",
    "Arrival": "tt2543164",
    "The Grand Budapest Hotel": "tt2278388",
}
DATASET_URL = "https://datasets.imdbws.com/title.ratings.tsv.gz"


class Command(BaseCommand):
    help = "Refresh IMDb scores from the official non-commercial ratings dataset."

    def handle(self, *args, **options):
        movies = list(Movie.objects.all())
        identifiers = {
            movie.pk: movie.imdb_id or TITLE_IDS.get(movie.title) for movie in movies
        }
        wanted = {value for value in identifiers.values() if value}
        ratings = {}
        request = Request(
            DATASET_URL, headers={"User-Agent": "MovieSpace-Educational-Lab/1.0"}
        )
        with urlopen(request, timeout=90) as response:
            with gzip.GzipFile(fileobj=response) as compressed:
                with io.TextIOWrapper(compressed, encoding="utf-8") as stream:
                    for row in csv.DictReader(stream, delimiter="\t"):
                        if row["tconst"] in wanted:
                            ratings[row["tconst"]] = (
                                Decimal(row["averageRating"]),
                                int(row["numVotes"]),
                            )
                            if len(ratings) == len(wanted):
                                break
        missing = wanted - ratings.keys()
        if missing:
            raise CommandError(
                "Ratings missing from dataset: " + ", ".join(sorted(missing))
            )
        updated = 0
        with transaction.atomic():
            for movie in movies:
                identifier = identifiers[movie.pk]
                if identifier not in ratings:
                    continue
                movie.imdb_id = identifier
                movie.imdb_rating, movie.imdb_votes = ratings[identifier]
                movie.imdb_updated_at = timezone.localdate()
                movie.save(
                    update_fields=[
                        "imdb_id",
                        "imdb_rating",
                        "imdb_votes",
                        "imdb_updated_at",
                    ]
                )
                updated += 1
                self.stdout.write(
                    f"{movie.title}: {movie.imdb_rating}/10 ({movie.imdb_votes:,} votes)"
                )
        self.stdout.write(
            self.style.SUCCESS(
                f"Updated {updated} movies from the official IMDb dataset."
            )
        )
