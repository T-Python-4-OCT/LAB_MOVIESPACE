import json
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from actors.models import Actor
from movies.models import Movie, MovieImage, Review


class Command(BaseCommand):
    help = 'Idempotently seed the bundled films, cast, galleries and clearly fictional sample reviews.'

    @transaction.atomic
    def handle(self, *args, **options):
        source = settings.BASE_DIR / 'movies' / 'seed_data.json'
        if not source.exists():
            raise CommandError('Missing bundled seed_data.json.')
        data = json.loads(source.read_text(encoding='utf-8'))
        # Validate every local source before making database/storage changes.
        paths = [a['avatar'] for a in data['actors']]
        paths += [m['poster'] for m in data['movies']]
        paths += [p for m in data['movies'] for p in m['gallery']]
        for path in paths:
            if not (settings.BASE_DIR / 'static/images' / path).is_file():
                raise CommandError(f'Missing bundled image: {path}')

        def attach(field, relative):
            target = 'seed/' + relative
            if not field.storage.exists(target):
                with (settings.BASE_DIR / 'static/images' / relative).open('rb') as stream:
                    target = field.storage.save(target, File(stream))
            if field.name != target:
                field.name = target
                field.instance.save() if field.instance.pk is None else field.instance.save(update_fields=[field.field.name])
        reviewers = {}
        for profile in data['reviewers']:
            username = profile['username']
            user, created = get_user_model().objects.get_or_create(
                username=username, defaults={**profile, 'password': make_password(None)}
            )
            if not created and (user.email != profile['email'] or user.is_staff or user.is_superuser):
                raise CommandError(f'Existing account conflicts with sample reviewer {username}.')
            reviewers[username] = user

        cast = {}
        for row in data['actors']:
            actor, created = Actor.objects.get_or_create(name=row['name'], defaults={'bio': row['bio']})
            if row.get('previous_bio'):
                Actor.objects.filter(pk=actor.pk, bio=row['previous_bio']).update(bio=row['bio'])
            if created or not actor.avatar:
                attach(actor.avatar, row['avatar'])
            cast[row['name']] = actor
        for row in data['movies']:
            defaults = {key: row[key] for key in ['description', 'release_year', 'category', 'age_rating']}
            movie, created = Movie.objects.get_or_create(title=row['title'], defaults=defaults)
            if created:
                movie.cast.set([cast[name] for name in row['cast']])
            if created or not movie.featured_image:
                attach(movie.featured_image, row['poster'])
            for relative in row['gallery']:
                target = 'seed/' + relative
                if not movie.images.filter(image=target).exists():
                    image = MovieImage(movie=movie)
                    attach(image.image, relative)
            for score, text, username in row['reviews']:
                author = reviewers[username]
                matching = Review.objects.filter(movie=movie, text=text)
                if matching.exists():
                    matching.filter(score=score, author__isnull=True).update(author=author)
                else:
                    Review.objects.create(movie=movie, text=text, score=score, author=author)
        self.stdout.write(self.style.SUCCESS(f"Seed ready: {len(data['movies'])} films, {len(data['actors'])} cast members."))
