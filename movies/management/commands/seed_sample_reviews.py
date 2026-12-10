"""Add clearly labeled demonstration reviews without replacing visitor reviews."""

import sqlite3
from datetime import datetime

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from movies.models import Movie, Review

SAMPLES = [
    ("The Batman", 4, "مراجعة تجريبية: أجواء مظلمة وتصوير جميل، مع قصة تحقيق تناسب محبي الغموض. الإيقاع هادئ في بعض الأجزاء."),
    ("The Conjuring", 3, "مراجعة تجريبية: توتر يتصاعد تدريجيًا وأجواء رعب تعتمد على الصوت والإضاءة. قد تبدو بعض الأفكار مألوفة لمحبي هذا النوع."),
    ("Arrival", 4, "مراجعة تجريبية: خيال علمي هادئ يركّز على اللغة والتواصل، ويترك مساحة للتفكير في تفاصيل القصة."),
    ("Inception", 5, "مراجعة تجريبية: فكرة مبتكرة وعالم بصري مميز، مع موسيقى تعزز التشويق. تفاصيل الأحلام تجعل القصة ممتعة للنقاش."),
    ("Interstellar", 5, "مراجعة تجريبية: رحلة تمزج الخيال العلمي بروابط العائلة، مع موسيقى مؤثرة وصور فضائية تمنح الفيلم طابعًا سينمائيًا مميزًا."),
    ("Coco", 4, "مراجعة تجريبية: عالم مليء بالألوان والموسيقى، وقصة دافئة عن العائلة والذكريات. اختيار جميل لمحبي الأنيميشن."),
]


class Command(BaseCommand):
    help = "Add six labeled sample reviews to existing catalog movies, without duplicates."

    def handle(self, *args, **options):
        movies = {movie.title: movie for movie in Movie.objects.filter(title__in=[row[0] for row in SAMPLES])}
        missing = {row[0] for row in SAMPLES} - movies.keys()
        if missing:
            raise CommandError("Missing catalog films: " + ", ".join(sorted(missing)))
        pending = []
        for title, score, message in SAMPLES:
            if not Review.objects.filter(movie=movies[title], text=message).exists():
                review = Review(movie=movies[title], score=score, text=message)
                review.full_clean()
                pending.append(review)
        if pending:
            folder = settings.BASE_DIR / "backups"
            folder.mkdir(exist_ok=True)
            backup = folder / ("before-sample-reviews-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".sqlite3")
            with sqlite3.connect(settings.DATABASES["default"]["NAME"]) as source, sqlite3.connect(backup) as target:
                source.backup(target)
            with transaction.atomic():
                for review in pending:
                    review.save()
        self.stdout.write(self.style.SUCCESS(f"Added {len(pending)} sample reviews. Existing reviews preserved."))
