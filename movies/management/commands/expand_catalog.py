"""Add the second collection after staging and validating all remote assets."""

import csv
import gzip
import hashlib
import io
import json
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.parse import quote

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from PIL import Image, ImageOps

from actors.models import Actor
from movies.models import Movie, MovieImage
from .seed_catalog import fetch
from .update_imdb_ratings import DATASET_URL


class Command(BaseCommand):
    help = "Add 12 sourced films with posters, three scenes, cast photos and IMDb ratings."

    def handle(self, *args, **options):
        base = settings.BASE_DIR
        cache = base / ".catalog-cache" / "expansion"
        cache.mkdir(parents=True, exist_ok=True)
        rows = json.loads((base / "movies/catalog_expansion.json").read_text(encoding="utf-8"))

        def cached(url, suffix):
            path = cache / (hashlib.sha256(url.encode()).hexdigest() + suffix)
            if not path.exists():
                last_error = None
                for _ in range(3):
                    try:
                        data = fetch(url)
                        path.write_bytes(data)
                        break
                    except Exception as error:
                        last_error = error
                else:
                    raise CommandError(f"Could not download {url}: {last_error}")
            return path.read_bytes()

        def image(url, landscape=False):
            raw = cached(url, ".image")
            with Image.open(io.BytesIO(raw)) as original:
                if landscape and original.width / original.height < 1.35:
                    return None
                picture = ImageOps.exif_transpose(original).convert("RGB")
                picture.thumbnail((1440, 1600))
                output = io.BytesIO()
                picture.save(output, "JPEG", quality=88)
                return output.getvalue()

        def wiki(page):
            return json.loads(cached("https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(page), ".json"))

        def prepare_movie(row):
            metadata = wiki(row["wiki"])
            page_url = f'https://www.acmodasi.in/amdb/movie/{row["tmdb"]}-{slugify(row["title"])}-{row["year"]}/images'
            html = cached(page_url, ".html").decode("utf-8")
            runtime = re.search(r"title=['\"]Runtime['\"][^>]*>[^<]*\((\d+) min\)", html)
            # Sources may round a partial final minute differently.
            if not runtime or abs(int(runtime[1]) - row["runtime"]) > 1:
                raise CommandError(f'Runtime source mismatch: {row["title"]}')
            poster_url = metadata.get("thumbnail", metadata.get("originalimage", {})).get("source")
            if not poster_url:
                raise CommandError(f'No poster: {row["title"]}')
            try:
                poster = image(poster_url)
            except Exception:
                poster_url = re.search(r'<meta property="og:image" content="([^"]+)"', html)[1]
                poster = image(poster_url)
            candidates = row.get("scene_urls") or list(dict.fromkeys(re.findall(r"https://www\.acmodasi\.in/amdb/images/movie/w1920/[^'\"\s<>]+", html)))
            scenes = []
            hashes = set()
            for url in candidates[:15]:
                data = image(url, landscape=True)
                digest = hashlib.sha256(data).hexdigest() if data else ""
                if data and digest not in hashes:
                    hashes.add(digest)
                    scenes.append((url, data))
                if len(scenes) == 3:
                    break
            if len(scenes) != 3:
                raise CommandError(f'Three landscape scenes unavailable: {row["title"]}')
            self.stdout.write(f'Prepared film: {row["title"]}')
            return row["title"], {"poster": poster, "poster_url": poster_url, "scenes": scenes, "page": page_url}

        names = sorted({name for row in rows for name in row["cast"]})

        def prepare_actor(name):
            existing = Actor.objects.filter(name=name).first()
            if existing and existing.avatar:
                return name, None
            pages = {"Allison Williams": "Allison_Williams_(actress)", "Patrick Wilson": "Patrick_Wilson_(American_actor)"}
            metadata = wiki(pages.get(name, name.replace(" ", "_")))
            source = metadata.get("thumbnail", metadata.get("originalimage", {})).get("source")
            if not source:
                raise CommandError(f"Actor photo unavailable: {name}")
            try:
                data = image(source)
            except Exception:
                source = source.replace("thumb.wikimedia.org", "upload.wikimedia.org")
                data = image(source)
            bio = metadata.get("extract", "").split(". ")[0] + "."
            return name, {"image": data, "source": source, "bio": bio,
                          "page": metadata["content_urls"]["desktop"]["page"]}

        with ThreadPoolExecutor(max_workers=3) as pool:
            films = dict(pool.map(prepare_movie, rows))
        with ThreadPoolExecutor(max_workers=3) as pool:
            actors = dict(pool.map(prepare_actor, names))

        ratings_file = cache / "title.ratings.tsv.gz"
        if not ratings_file.exists():
            ratings_file.write_bytes(fetch(DATASET_URL))
        wanted = {row["imdb"] for row in rows}
        ratings = {}
        with gzip.open(ratings_file, "rt", encoding="utf-8") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                if row["tconst"] in wanted:
                    ratings[row["tconst"]] = row
        if ratings.keys() != wanted:
            raise CommandError("IMDb dataset did not contain every requested film.")

        backups = base / "backups"
        backups.mkdir(exist_ok=True)
        backup = backups / ("before-expansion-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".sqlite3")
        with sqlite3.connect(settings.DATABASES["default"]["NAME"]) as source, sqlite3.connect(backup) as target:
            source.backup(target)

        sources = {"imported_at": timezone.now().isoformat(), "ratings": DATASET_URL, "films": [], "actors": {}}
        with transaction.atomic():
            cast = {}
            for name, asset in actors.items():
                actor, _ = Actor.objects.get_or_create(name=name, defaults={"bio": asset["bio"] if asset else ""})
                if asset and not actor.avatar:
                    actor.avatar.save(f"expanded-{slugify(name)}.jpg", ContentFile(asset["image"]))
                cast[name] = actor
                if asset:
                    sources["actors"][name] = {k: asset[k] for k in ("page", "source")}
            for row in rows:
                asset = films[row["title"]]
                score = ratings[row["imdb"]]
                movie, created = Movie.objects.get_or_create(title=row["title"], release_year=row["year"], defaults={
                    "description": row["description"], "category": row["category"], "age_rating": row["age"],
                    "runtime_minutes": row["runtime"], "imdb_id": row["imdb"], "imdb_rating": score["averageRating"],
                    "imdb_votes": int(score["numVotes"]), "imdb_updated_at": timezone.localdate(),
                })
                if created:
                    movie.featured_image.save(f"expanded-{slugify(movie.title)}.jpg", ContentFile(asset["poster"]))
                    movie.cast.set([cast[name] for name in row["cast"]])
                    for index, (_, data) in enumerate(asset["scenes"], 1):
                        scene = MovieImage(movie=movie)
                        scene.image.save(f"expanded-{slugify(movie.title)}-{index}.jpg", ContentFile(data))
                sources["films"].append({"title": movie.title, "wiki": "https://en.wikipedia.org/wiki/" + quote(row["wiki"]),
                                         "poster": asset["poster_url"], "scenes_page": asset["page"],
                                         "scenes": [url for url, _ in asset["scenes"]]})
        (base / "expansion-sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2), encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Collection ready: {Movie.objects.count()} movies, {Actor.objects.count()} actors. Backup: {backup.name}"))
