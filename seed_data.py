"""
Seed MovieSpace with sample actors, movies and reviews.

Run from the project folder (with venv active):
    python seed_data.py

Safe to run more than once: existing actors/movies (same name/title) are skipped.

Images: put your own downloaded images here (jpg, jpeg, png or webp):
    seed_images/actors/<name>.jpg    e.g. seed_images/actors/tom_hardy.jpg
    seed_images/movies/<title>.jpg   e.g. seed_images/movies/the_dark_knight.jpg
    seed_images/gallery/<title>_1.jpg, <title>_2.jpg ...   e.g. seed_images/gallery/inception_1.jpg
Missing images are replaced by a generated placeholder (gallery images are simply skipped).
Running again after adding images swaps placeholders for the real images.
"""
import io
import os
import textwrap

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'moviespace.settings')
django.setup()

from django.core.files.base import ContentFile  # noqa: E402 (needs django.setup() first)
from PIL import Image, ImageDraw, ImageFont  # noqa: E402 (needs django.setup() first)

from actors.models import Actor  # noqa: E402 (needs django.setup() first)
from movies.models import Movie, MovieImage, Review  # noqa: E402 (needs django.setup() first)


# ---------- Sample data ----------

ACTORS = [
    ('Michael Caine', 'English actor with a career spanning more than six decades and two Academy Awards.'),
    ('Christian Bale', 'British actor known for dramatic physical transformations and for playing Batman.'),
    ('Tom Hardy', 'English actor known for intense roles such as Bane and Mad Max.'),
    ('Leonardo DiCaprio', 'American actor and producer who won the Academy Award for Best Actor for The Revenant.'),
    ('Anne Hathaway', 'American actress and Academy Award winner known for drama and comedy roles.'),
    ('Matthew McConaughey', 'American actor who won the Academy Award for Dallas Buyers Club.'),
    ('Ben Stiller', 'American comedian, actor and director.'),
    ('Emily Blunt', 'British actress known for A Quiet Place and Edge of Tomorrow.'),
    ('Johnny Depp', 'American actor whose first film role was in A Nightmare on Elm Street.'),
    ('Rebecca Hall', 'English actress and director known for psychological dramas.'),
    ('Ryan Gosling', 'Canadian actor known for La La Land and Drive.'),
    ('Emma Stone', 'American actress who won the Academy Award for La La Land.'),
]

# (title, year, category, age_rating, description, cast names)
MOVIES = [
    ('The Dark Knight', 2008, 'Action', 'PG-13',
     'Batman faces the Joker, a criminal mastermind who pushes Gotham City into chaos.',
     ['Christian Bale', 'Michael Caine']),
    ('The Dark Knight Rises', 2012, 'Action', 'PG-13',
     'Eight years later, Batman returns to protect Gotham from the masked terrorist Bane.',
     ['Christian Bale', 'Tom Hardy', 'Anne Hathaway', 'Michael Caine']),
    ('Inception', 2010, 'Sci-Fi', 'PG-13',
     "A thief who steals secrets through dreams is hired to plant an idea in someone's mind.",
     ['Leonardo DiCaprio', 'Tom Hardy', 'Michael Caine']),
    ('Interstellar', 2014, 'Sci-Fi', 'PG-13',
     'A team of astronauts travels through a wormhole to find a new home for humanity.',
     ['Matthew McConaughey', 'Anne Hathaway', 'Michael Caine']),
    ('Night at the Museum', 2006, 'Comedy', 'PG',
     'A new night guard discovers that the museum exhibits come to life after dark.',
     ['Ben Stiller']),
    ('A Quiet Place', 2018, 'Horror', 'PG-13',
     'A family must live in silence to hide from creatures that hunt by sound.',
     ['Emily Blunt']),
    ('A Nightmare on Elm Street', 1984, 'Horror', '16+',
     'A group of teenagers is hunted in their dreams by Freddy Krueger.',
     ['Johnny Depp']),
    ('The Night House', 2021, 'Horror', '18+',
     'A widow alone in the lakeside house her husband built uncovers his disturbing secrets.',
     ['Rebecca Hall']),
    ('The Revenant', 2015, 'Drama', '18+',
     'A frontiersman left for dead in the wilderness fights to survive and seeks revenge.',
     ['Leonardo DiCaprio', 'Tom Hardy']),
    ('La La Land', 2016, 'Romance', 'PG-13',
     'A jazz pianist and an aspiring actress fall in love while chasing their dreams in Los Angeles.',
     ['Ryan Gosling', 'Emma Stone']),
]

# (movie title, score, text) - added in this order, so the last one is the newest
REVIEWS = [
    ('Night at the Museum', 3, 'Fun for the family, but the jokes get repetitive.'),
    ('The Dark Knight', 4, 'Great sequel to Batman Begins.'),
    ('A Quiet Place', 4, 'Very tense. I was holding my breath the whole time.'),
    ('Interstellar', 4, 'Beautiful and emotional, though a bit long.'),
    ('Inception', 5, 'Mind-bending story with amazing visuals.'),
    ('The Dark Knight', 5, 'The best superhero movie ever made. The Joker is unforgettable.'),
]

CATEGORY_COLORS = {
    'Action': (180, 40, 40),
    'Comedy': (215, 150, 20),
    'Drama': (60, 90, 150),
    'Horror': (40, 20, 40),
    'Sci-Fi': (20, 110, 130),
    'Romance': (190, 70, 120),
    'Animation': (60, 150, 70),
}


# ---------- Image helpers ----------

def load_font(size):
    for name in ('arialbd.ttf', 'arial.ttf', 'DejaVuSans-Bold.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_image(text, size, color, subtitle=''):
    """Create a JPEG with centered text and return it as a Django file."""
    img = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(img)
    width, height = size

    # Simple frame
    draw.rectangle([10, 10, width - 11, height - 11], outline=(245, 197, 24), width=4)

    title_font = load_font(int(width / 11))
    small_font = load_font(int(width / 20))

    lines = textwrap.wrap(text, width=14)
    line_height = int(width / 9)
    y = height // 2 - (len(lines) * line_height) // 2

    for line in lines:
        line_width = draw.textlength(line, font=title_font)
        draw.text(((width - line_width) / 2, y), line, fill='white', font=title_font)
        y += line_height

    if subtitle:
        sub_width = draw.textlength(subtitle, font=small_font)
        draw.text(((width - sub_width) / 2, height - line_height * 1.5), subtitle,
                  fill=(245, 197, 24), font=small_font)

    buffer = io.BytesIO()
    img.save(buffer, 'JPEG', quality=90)
    return ContentFile(buffer.getvalue())


def slugify_name(text):
    return ''.join(ch.lower() if ch.isalnum() else '_' for ch in text).strip('_')


IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp')


def find_real_image(folder, name):
    """Look for seed_images/<folder>/<slug>.jpg|.jpeg|.png|.webp downloaded by the user."""
    slug = slugify_name(name)
    for ext in IMAGE_EXTENSIONS:
        path = os.path.join('seed_images', folder, slug + ext)
        if os.path.exists(path):
            with open(path, 'rb') as file:
                return ContentFile(file.read()), f'{slug}_real{ext}'
    return None, None


def set_image(field, folder, name, placeholder_maker):
    """Use the user's real image if it exists, otherwise a generated placeholder."""
    real_file, real_name = find_real_image(folder, name)
    if real_file:
        field.save(real_name, real_file, save=False)
        return 'real image'
    field.save(f'{slugify_name(name)}.jpg', placeholder_maker(), save=False)
    return 'placeholder'


def replace_with_real_image(obj, field, folder, name):
    """For records that already exist: swap a placeholder for a real image if one was added."""
    if '_real' in os.path.basename(field.name):
        return False
    real_file, real_name = find_real_image(folder, name)
    if not real_file:
        return False
    field.delete(save=False)
    field.save(real_name, real_file, save=False)
    obj.save()
    return True


# ---------- Seeding ----------

def seed_actors():
    actors = {}
    for name, bio in ACTORS:
        actor = Actor.objects.filter(name=name).first()
        if actor:
            if replace_with_real_image(actor, actor.avatar, 'actors', name):
                print(f'  * Actor image updated: {name}')
            else:
                print(f'  - Actor exists, skipped: {name}')
        else:
            actor = Actor(name=name, bio=bio)
            source = set_image(actor.avatar, 'actors', name,
                               lambda: make_image(name, (400, 400), (45, 45, 55)))
            actor.save()
            print(f'  + Actor added: {name} ({source})')
        actors[name] = actor
    return actors


def seed_movies(actors):
    new_titles = []
    for title, year, category, age_rating, description, cast_names in MOVIES:
        existing = Movie.objects.filter(title=title).first()
        if existing:
            if replace_with_real_image(existing, existing.featured_image, 'movies', title):
                print(f'  * Movie image updated: {title}')
            else:
                print(f'  - Movie exists, skipped: {title}')
            continue

        movie = Movie(
            title=title,
            release_year=year,
            category=category,
            age_rating=age_rating,
            description=description,
        )
        source = set_image(movie.featured_image, 'movies', title,
                           lambda: make_image(title, (400, 600), CATEGORY_COLORS[category],
                                              subtitle=f'{year} · {category} · {age_rating}'))
        movie.save()

        movie.cast.set([actors[name] for name in cast_names])
        new_titles.append(title)
        print(f'  + Movie added: {title} (cast: {len(cast_names)}, {source})')
    return new_titles


def seed_reviews(new_titles):
    for title, score, text in REVIEWS:
        if title not in new_titles:
            continue
        movie = Movie.objects.get(title=title)
        Review.objects.create(movie=movie, score=score, text=text)
        print(f'  + Review added: {title} ({score}/5)')


def seed_gallery():
    """Add gallery images from seed_images/gallery/<title>_1.jpg, _2.jpg ... (up to 5 per movie)."""
    for title, *_ in MOVIES:
        movie = Movie.objects.filter(title=title).first()
        if not movie:
            continue
        slug = slugify_name(title)
        for number in range(1, 6):
            name = f'{slug}_{number}'
            if movie.images.filter(image__contains=f'{name}_gallery').exists():
                continue
            for ext in IMAGE_EXTENSIONS:
                path = os.path.join('seed_images', 'gallery', name + ext)
                if os.path.exists(path):
                    with open(path, 'rb') as file:
                        movie_image = MovieImage(movie=movie)
                        movie_image.image.save(f'{name}_gallery{ext}', ContentFile(file.read()), save=False)
                        movie_image.save()
                    print(f'  + Gallery image added: {title} #{number}')
                    break


def make_gallery_samples():
    """Save two images in sample_gallery/ for testing the gallery upload manually."""
    os.makedirs('sample_gallery', exist_ok=True)
    for number, color in ((1, (20, 110, 130)), (2, (120, 60, 160))):
        path = os.path.join('sample_gallery', f'gallery_{number}.jpg')
        with open(path, 'wb') as file:
            file.write(make_image(f'Scene {number}', (600, 400), color).read())
    print('  + Gallery test images saved in sample_gallery/')


if __name__ == '__main__':
    print('Adding actors...')
    actors = seed_actors()
    print('Adding movies...')
    new_titles = seed_movies(actors)
    print('Adding reviews...')
    seed_reviews(new_titles)
    print('Adding gallery images...')
    seed_gallery()
    print('Preparing gallery test images...')
    make_gallery_samples()
    print(f'\nDone! Actors: {Actor.objects.count()}, '
          f'Movies: {Movie.objects.count()}, Reviews: {Review.objects.count()}, '
          f'Gallery images: {MovieImage.objects.count()}')
