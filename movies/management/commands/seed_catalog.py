"""Download sourced artwork and load a real-film starter collection."""

import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from io import BytesIO
from urllib.parse import quote
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from PIL import Image, ImageOps

from actors.models import Actor
from movies.catalog_runtimes import CATALOG_RUNTIMES
from movies.models import Movie, MovieImage

ACTORS = {
    "Matt Damon": (
        "Matt_Damon",
        "American actor and screenwriter known for The Martian, Good Will Hunting, and the Bourne films.",
    ),
    "Jessica Chastain": (
        "Jessica_Chastain",
        "American actor known for Interstellar, The Martian, and Zero Dark Thirty.",
    ),
    "Daniel Craig": (
        "Daniel_Craig",
        "British actor known for playing James Bond and detective Benoit Blanc in the Knives Out films.",
    ),
    "Ana de Armas": (
        "Ana_de_Armas",
        "Cuban and Spanish actor known for Knives Out, Blade Runner 2049, and No Time to Die.",
    ),
    "Ryan Gosling": (
        "Ryan_Gosling",
        "Canadian actor known for La La Land, Drive, and Blade Runner 2049.",
    ),
    "Emma Stone": (
        "Emma_Stone",
        "American actor known for La La Land, The Favourite, and Poor Things.",
    ),
    "Tom Hardy": (
        "Tom_Hardy",
        "British actor known for Mad Max: Fury Road, Inception, and The Dark Knight Rises.",
    ),
    "Charlize Theron": (
        "Charlize_Theron",
        "South African and American actor known for Mad Max: Fury Road, Monster, and Atomic Blonde.",
    ),
    "Amy Adams": (
        "Amy_Adams",
        "American actor known for Arrival, Enchanted, and American Hustle.",
    ),
    "Jeremy Renner": (
        "Jeremy_Renner",
        "American actor known for Arrival, The Hurt Locker, and playing Hawkeye in the Marvel films.",
    ),
    "Ralph Fiennes": (
        "Ralph_Fiennes",
        "British actor known for The Grand Budapest Hotel, The English Patient, and the Harry Potter films.",
    ),
    "Saoirse Ronan": (
        "Saoirse_Ronan",
        "Irish and American actor known for Lady Bird, Little Women, and The Grand Budapest Hotel.",
    ),
    "Matthew McConaughey": (
        "Matthew_McConaughey",
        "American actor known for Interstellar, Dallas Buyers Club, and True Detective.",
    ),
    "Anne Hathaway": (
        "Anne_Hathaway",
        "American actor whose films include Interstellar, Les Misérables, and The Devil Wears Prada.",
    ),
    "Leonardo DiCaprio": (
        "Leonardo_DiCaprio",
        "American actor known for Inception, Titanic, and The Revenant.",
    ),
    "Cillian Murphy": (
        "Cillian_Murphy",
        "Irish actor known for Oppenheimer, Inception, and his role as Thomas Shelby in Peaky Blinders.",
    ),
    "Christian Bale": (
        "Christian_Bale",
        "British actor known for portraying Bruce Wayne in The Dark Knight trilogy and for The Prestige.",
    ),
    "Heath Ledger": (
        "Heath_Ledger",
        "Australian actor remembered for his performances in The Dark Knight and Brokeback Mountain.",
    ),
    "Emily Blunt": (
        "Emily_Blunt",
        "British actor known for A Quiet Place, Oppenheimer, and Edge of Tomorrow.",
    ),
    "Timothée Chalamet": (
        "Timothée_Chalamet",
        "American and French actor known for Dune, Little Women, and Call Me by Your Name.",
    ),
    "Rebecca Ferguson": (
        "Rebecca_Ferguson",
        "Swedish actor known for Dune, the Mission: Impossible films, and Silo.",
    ),
    "John Krasinski": (
        "John_Krasinski",
        "American actor and filmmaker who directed and starred in A Quiet Place and played Jim Halpert in The Office.",
    ),
}
MOVIES = [
    (
        "The Martian",
        "The_Martian_(film)",
        2015,
        "Science Fiction",
        "PG-13",
        "Stranded on Mars after a fierce storm, astronaut Mark Watney uses science, ingenuity, and humor to survive while a team on Earth plans a rescue.",
        ["Matt Damon", "Jessica Chastain"],
    ),
    (
        "Knives Out",
        "Knives_Out",
        2019,
        "Thriller",
        "PG-13",
        "Detective Benoit Blanc investigates the death of a wealthy mystery writer, uncovering secrets and shifting loyalties within an eccentric family.",
        ["Daniel Craig", "Ana de Armas"],
    ),
    (
        "La La Land",
        "La_La_Land",
        2016,
        "Drama",
        "PG-13",
        "An aspiring actor and a jazz pianist fall in love in Los Angeles while chasing dreams that pull their lives in different directions.",
        ["Ryan Gosling", "Emma Stone"],
    ),
    (
        "Mad Max: Fury Road",
        "Mad_Max:_Fury_Road",
        2015,
        "Action",
        "18+",
        "In a desert wasteland, Max joins Imperator Furiosa and a group of fugitives in a desperate escape from a ruthless warlord.",
        ["Tom Hardy", "Charlize Theron"],
    ),
    (
        "Arrival",
        "Arrival_(film)",
        2016,
        "Science Fiction",
        "PG-13",
        "A linguist is recruited to communicate with mysterious visitors from space, discovering a language that changes her understanding of time.",
        ["Amy Adams", "Jeremy Renner"],
    ),
    (
        "The Grand Budapest Hotel",
        "The_Grand_Budapest_Hotel",
        2014,
        "Comedy",
        "16+",
        "A meticulous hotel concierge and his young lobby boy become entangled in an art theft, a family inheritance, and an extraordinary adventure across Europe.",
        ["Ralph Fiennes", "Saoirse Ronan"],
    ),
    (
        "Interstellar",
        "Interstellar_(film)",
        2014,
        "Science Fiction",
        "PG-13",
        "As Earth becomes increasingly uninhabitable, a former pilot joins a mission through a wormhole to find a new home for humanity.",
        ["Matthew McConaughey", "Anne Hathaway"],
    ),
    (
        "Inception",
        "Inception",
        2010,
        "Science Fiction",
        "PG-13",
        "A specialist who steals secrets through shared dreams accepts a seemingly impossible task: planting an idea in another person’s mind.",
        ["Leonardo DiCaprio", "Cillian Murphy"],
    ),
    (
        "The Dark Knight",
        "The_Dark_Knight",
        2008,
        "Action",
        "PG-13",
        "Batman faces a criminal mastermind whose escalating attacks push Gotham City and its protectors to their limits.",
        ["Christian Bale", "Heath Ledger", "Cillian Murphy"],
    ),
    (
        "Oppenheimer",
        "Oppenheimer_(film)",
        2023,
        "Drama",
        "18+",
        "Physicist J. Robert Oppenheimer leads the Los Alamos laboratory during the Manhattan Project, then confronts the consequences of his work.",
        ["Cillian Murphy", "Emily Blunt"],
    ),
    (
        "Dune",
        "Dune_(2021_film)",
        2021,
        "Adventure",
        "PG-13",
        "Paul Atreides travels to the desert planet Arrakis, where competing powers fight for control of a resource that shapes the future of the universe.",
        ["Timothée Chalamet", "Rebecca Ferguson"],
    ),
    (
        "A Quiet Place",
        "A_Quiet_Place",
        2018,
        "Horror",
        "16+",
        "A family survives in near silence after creatures that hunt by sound devastate their world.",
        ["Emily Blunt", "John Krasinski"],
    ),
]
BACKDROPS = {
    "Interstellar": "https://image.tmdb.org/t/p/original/xJHokMbljvjADYdit5fK5VQsXEG.jpg",
    "Inception": "https://image.tmdb.org/t/p/original/s3TBrRGB1iav7gFOCNx3H31MoES.jpg",
}
POSTER_FALLBACKS = {
    "The Grand Budapest Hotel": "https://image.tmdb.org/t/p/w780/eWdyYQreja6JGCzqHWXpWHDrrPo.jpg",
    "Dune": "https://image.tmdb.org/t/p/w780/d5NXSklXo0qyIYkgV94XAgMIckC.jpg",
    "A Quiet Place": "https://image.tmdb.org/t/p/w780/nAU74GmpUk7t5iklEp3bufwDq4n.jpg",
}


def fetch(url):
    with urlopen(
        Request(url, headers={"User-Agent": "MovieSpace-Educational-Lab/1.0"}),
        timeout=45,
    ) as response:
        return response.read()


def get_asset(item):
    name, page = item
    cache = settings.BASE_DIR / ".catalog-cache"
    cache.mkdir(exist_ok=True)
    cached_image = cache / (page + ".jpg")
    cached_source = cache / (page + ".json")
    if cached_image.exists() and cached_source.exists():
        return (
            name,
            cached_image.read_bytes(),
            json.loads(cached_source.read_text(encoding="utf-8")),
        )
    metadata = json.loads(
        fetch("https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(page))
    )
    source = metadata.get("thumbnail", metadata.get("originalimage"))
    if not source:
        raise ValueError(f"No photograph or poster found for {name}")
    image_url = source["source"]
    try:
        raw = fetch(image_url)
    except Exception:
        # The standard thumbnail host remains available when the media proxy is rate limited.
        image_url = POSTER_FALLBACKS.get(
            name, image_url.replace("thumb.wikimedia.org", "upload.wikimedia.org")
        )
        raw = fetch(image_url)
    image = ImageOps.exif_transpose(Image.open(BytesIO(raw))).convert("RGB")
    image.thumbnail((1200, 1600))
    output = BytesIO()
    image.save(output, "JPEG", quality=90)
    source = {"page": metadata["content_urls"]["desktop"]["page"], "image": image_url}
    cached_image.write_bytes(output.getvalue())
    cached_source.write_text(json.dumps(source), encoding="utf-8")
    print("Downloaded:", name, flush=True)
    return name, output.getvalue(), source


class Command(BaseCommand):
    help = "Install real movies and actor photos, replacing only the original fictional demo records."

    def handle(self, *args, **options):
        # Fetch and verify every image before touching the catalog.
        items = [(name, page) for name, (page, _) in ACTORS.items()] + [
            (row[0], row[1]) for row in MOVIES
        ]
        with ThreadPoolExecutor(max_workers=2) as pool:
            assets = {
                name: (data, source)
                for name, data, source in pool.map(get_asset, items)
            }
        backdrops = {}
        for name, url in BACKDROPS.items():
            raw = fetch(url)
            Image.open(BytesIO(raw)).verify()
            backdrops[name] = raw

        backup_dir = settings.BASE_DIR / "backups"
        backup_dir.mkdir(exist_ok=True)
        backup = backup_dir / (
            "before-real-catalog-"
            + datetime.now().strftime("%Y%m%d-%H%M%S")
            + ".sqlite3"
        )
        with (
            sqlite3.connect(settings.DATABASES["default"]["NAME"]) as source,
            sqlite3.connect(backup) as destination,
        ):
            source.backup(destination)

        with transaction.atomic():
            actors = {}
            for i, (name, (_, bio)) in enumerate(ACTORS.items()):
                actor, created = Actor.objects.get_or_create(
                    name=name, defaults={"bio": bio}
                )
                if created or not actor.avatar:
                    actor.avatar.save(f"cast-{i}.jpg", ContentFile(assets[name][0]))
                actors[name] = actor
            for i, (title, _, year, category, rating, description, cast) in enumerate(
                MOVIES
            ):
                movie, created = Movie.objects.get_or_create(
                    title=title,
                    defaults={
                        "release_year": year,
                        "category": category,
                        "age_rating": rating,
                        "description": description,
                    },
                )
                if created or not movie.featured_image:
                    movie.featured_image.save(
                        f"film-{i}.jpg", ContentFile(assets[title][0])
                    )
                if created:
                    movie.cast.set([actors[name] for name in cast])
                if movie.runtime_minutes is None and title in CATALOG_RUNTIMES:
                    movie.runtime_minutes = CATALOG_RUNTIMES[title]
                    movie.save(update_fields=["runtime_minutes"])
            # Additional film links for actors who appear in several titles.
            Movie.objects.get(title="Interstellar").cast.add(
                actors["Matt Damon"], actors["Jessica Chastain"]
            )
            Movie.objects.get(title="Inception").cast.add(actors["Tom Hardy"])
            Movie.objects.get(title="Oppenheimer").cast.add(actors["Matt Damon"])
            for movie in Movie.objects.filter(title__in=backdrops):
                title = movie.title
                if title in backdrops and not movie.gallery.exists():
                    picture = MovieImage(movie=movie)
                    picture.image.save(
                        f"{slugify(title)}-backdrop.jpg", ContentFile(backdrops[title])
                    )
            Movie.objects.filter(
                title__in=[
                    "Beyond the Blue",
                    "The Last Light",
                    "Night Passage",
                    "Wild Horizon",
                    "City of Echoes",
                    "A Little More Time",
                ]
            ).delete()
            Actor.objects.filter(
                name__in=["Amelia Hart", "Daniel Reyes", "Maya Chen", "Oliver Brooks"],
                movies__isnull=True,
            ).delete()

        sources = {name: value[1] for name, value in assets.items()}
        sources["backdrops"] = BACKDROPS
        target = settings.BASE_DIR / "catalog-sources.json"
        target.write_text(
            json.dumps(sources, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Loaded {len(MOVIES)} real movies and {len(ACTORS)} actor photographs. Backup: {backup.name}"
            )
        )
