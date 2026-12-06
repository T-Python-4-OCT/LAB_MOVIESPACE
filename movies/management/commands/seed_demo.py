"""An idempotent fictional collection with locally generated poster artwork."""

import random
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

from actors.models import Actor
from movies.models import Movie, MovieImage, Review


def artwork(title, color, mode=0, portrait=False):
    rng = random.Random(title)
    image = Image.new("RGB", (720, 1080))
    draw = ImageDraw.Draw(image)
    for y in range(1080):
        t = y / 1080
        draw.line(
            (0, y, 720, y), fill=tuple(int(c * (0.18 + 0.65 * (1 - t))) for c in color)
        )
    for _ in range(220):
        x, y = rng.randrange(720), rng.randrange(1000)
        draw.ellipse((x, y, x + 2, y + 2), fill=(160, 170, 170))
    if portrait:
        # Illustrated avatar, deliberately fictional rather than a real headshot.
        draw.ellipse((80, 680, 640, 1350), fill=tuple(int(c * 0.35) for c in color))
        draw.rounded_rectangle((285, 540, 435, 820), radius=50, fill=(157, 111, 85))
        draw.ellipse((200, 220, 520, 690), fill=(187, 140, 110))
        draw.pieslice((185, 170, 535, 550), 180, 360, fill=(32, 28, 30))
        draw.ellipse((265, 420, 282, 433), fill=(28, 25, 25))
        draw.ellipse((430, 420, 447, 433), fill=(28, 25, 25))
        draw.arc((307, 492, 411, 563), 0, 170, fill=(85, 44, 39), width=5)
    elif mode % 3 == 0:
        draw.ellipse(
            (130, 140, 590, 600), fill=tuple(min(255, int(c * 1.35)) for c in color)
        )
        draw.ellipse((195, 170, 620, 595), fill=(15, 23, 31))
        for j in range(6):
            points = (
                [(0, 850 + j * 45)]
                + [
                    (x, 650 + j * 42 + rng.randrange(-100, 100))
                    for x in range(0, 800, 60)
                ]
                + [(720, 1080), (0, 1080)]
            )
            draw.polygon(points, fill=(15 + j * 3, 30 + j * 3, 36 + j * 3))
    elif mode % 3 == 1:
        draw.ellipse((170, 180, 550, 560), fill=(239, 178, 105))
        for x in range(0, 720, 38):
            top = rng.randrange(450, 850)
            draw.rectangle((x, top, x + 32, 1080), fill=(15, 25, 32))
            for y in range(top + 12, 1000, 24):
                if rng.random() > 0.5:
                    draw.rectangle((x + 8, y, x + 12, y + 5), fill=color)
    else:
        for j in range(18, 0, -1):
            inset = j * 16
            draw.rectangle(
                (inset, 160 + inset, 720 - inset, 1080 - inset),
                outline=tuple(min(255, int(c * (0.4 + j / 25))) for c in color),
                width=5,
            )
        draw.ellipse((330, 670, 390, 730), fill=(12, 16, 20))
        draw.polygon(
            [(340, 720), (380, 720), (407, 885), (312, 885)], fill=(12, 16, 20)
        )
    if not portrait:
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 56)
            small = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 18)
        except OSError:
            font = ImageFont.load_default(size=48)
            small = ImageFont.load_default(size=18)
        draw.text(
            (48, 65),
            "M O V I E S P A C E   O R I G I N A L S",
            font=small,
            fill=(235, 235, 220),
        )
        words = title.upper().split()
        lines = []
        line = ""
        for word in words:
            if len(line + " " + word) > 16:
                lines.append(line)
                line = word
            else:
                line = (line + " " + word).strip()
        lines.append(line)
        draw.text(
            (45, 840), "\n".join(lines), font=font, fill=(247, 243, 222), spacing=8
        )
        draw.text(
            (48, 1010),
            "A STORY WORTH GETTING LOST IN",
            font=small,
            fill=(221, 221, 205),
        )
    out = BytesIO()
    image.save(out, format="JPEG", quality=90)
    return ContentFile(out.getvalue())


class Command(BaseCommand):
    help = "Create fictional sample movies, actors, reviews and local artwork; safe to repeat."

    def handle(self, *args, **options):
        actors = []
        for i, name in enumerate(
            ["Amelia Hart", "Daniel Reyes", "Maya Chen", "Oliver Brooks"]
        ):
            actor, created = Actor.objects.get_or_create(
                name=name,
                defaults={
                    "bio": f"{name} is a fictional performer in the MovieSpace sample collection, known for thoughtful characters and a love of independent cinema."
                },
            )
            if created:
                actor.avatar.save(
                    f"actor-{i}.jpg",
                    artwork(
                        name,
                        [
                            (155, 136, 105),
                            (90, 133, 157),
                            (151, 109, 121),
                            (105, 145, 126),
                        ][i],
                        portrait=True,
                    ),
                )
            actors.append(actor)
        data = [
            (
                "Beyond the Blue",
                2025,
                "Science Fiction",
                "PG-13",
                (70, 145, 174),
                "An astronomer follows a signal beyond the edge of mapped space, where a distant ocean holds the memory of a lost civilization.",
            ),
            (
                "The Last Light",
                2024,
                "Drama",
                "PG",
                (204, 139, 78),
                "A lighthouse keeper and a young traveler form an unlikely friendship during the final summer before their coastal village changes forever.",
            ),
            (
                "Night Passage",
                2025,
                "Horror",
                "16+",
                (129, 83, 125),
                "On the last train out of the city, a photographer notices that every station leads back to a forgotten night.",
            ),
            (
                "Wild Horizon",
                2023,
                "Adventure",
                "PG",
                (91, 146, 114),
                "Two estranged siblings cross an uncharted mountain range to finish the journey their mother never could.",
            ),
            (
                "City of Echoes",
                2024,
                "Action",
                "16+",
                (183, 112, 64),
                "A courier with one final delivery must navigate a city where every message could change the future.",
            ),
            (
                "A Little More Time",
                2025,
                "Comedy",
                "G",
                (167, 144, 94),
                "A perpetually late chef gets a chance to relive the most chaotic dinner service of her life, one small mistake at a time.",
            ),
        ]
        for i, (title, year, category, rating, color, description) in enumerate(data):
            movie, created = Movie.objects.get_or_create(
                title=title,
                defaults={
                    "release_year": year,
                    "category": category,
                    "age_rating": rating,
                    "description": description,
                },
            )
            if created:
                movie.featured_image.save(f"poster-{i}.jpg", artwork(title, color, i))
                movie.cast.set([actors[i % 4], actors[(i + 1) % 4]])
                Review.objects.create(
                    movie=movie,
                    score=5 if i == 0 else 4,
                    text=[
                        "A beautiful reminder of why we fall in love with movies. The final scene stayed with me long after the credits.",
                        "Wonderful atmosphere and a cast that makes every quiet moment count.",
                        "Visually striking, thoughtful, and well worth an evening.",
                    ][i % 3],
                )
                if i == 0:
                    for j in range(2):
                        picture = MovieImage(movie=movie)
                        picture.image.save(
                            f"scene-{j}.jpg", artwork("Beyond the Blue", color, j + 1)
                        )
        self.stdout.write(
            self.style.SUCCESS(
                "MovieSpace demo collection is ready. Sample titles and people are fictional."
            )
        )
