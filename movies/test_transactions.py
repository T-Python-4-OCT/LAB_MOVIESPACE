"""Verify rollback of related writes and defer file removal until commit."""

from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse

from actors.models import Actor
from .forms import MovieForm
from .models import Movie, MovieImage
from .tests import upload


class MovieTransactionTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        media = override_settings(MEDIA_ROOT=folder.name)
        media.enable()
        self.addCleanup(media.disable)
        admin = get_user_model().objects.create_user("transaction_admin", is_staff=True)
        self.client.force_login(admin)
        self.actor = Actor.objects.create(name="Original cast", bio="Biography.")
        self.replacement = Actor.objects.create(name="New cast", bio="Biography.")
        self.movie = Movie.objects.create(
            title="Original title", description="Story.", release_year=2025,
            category="Drama", age_rating="PG", featured_image="movies/existing.jpg",
        )
        self.movie.cast.add(self.actor)

    def data(self, **changes):
        values = {
            "title": "Updated title", "description": "Updated story.",
            "release_year": 2026, "category": "Action", "age_rating": "PG",
            "cast": [self.replacement.pk],
        }
        values.update(changes)
        return values

    def fail_after_cast_save(self, form):
        # Raise after the relationship changes, not before any DB work happens.
        self.original_save_m2m(form)
        raise IntegrityError("Simulated failure after saving cast")

    def test_failed_edit_restores_movie_and_original_cast(self):
        self.original_save_m2m = MovieForm._save_m2m
        with patch.object(MovieForm, "_save_m2m", lambda form: self.fail_after_cast_save(form)):
            with self.assertRaises(IntegrityError):
                self.client.post(reverse("movie_edit", args=[self.movie.pk]), self.data())
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.title, "Original title")
        self.assertEqual(self.movie.category, "Drama")
        self.assertEqual(list(self.movie.cast.all()), [self.actor])

    def test_failed_creation_leaves_no_movie_or_cast_links(self):
        self.original_save_m2m = MovieForm._save_m2m
        before = Movie.cast.through.objects.count()
        with patch.object(MovieForm, "_save_m2m", lambda form: self.fail_after_cast_save(form)):
            with self.assertRaises(IntegrityError):
                self.client.post(reverse("movie_add"), self.data(featured_image=upload()))
        self.assertFalse(Movie.objects.filter(title="Updated title").exists())
        self.assertEqual(Movie.cast.through.objects.count(), before)

    def test_successful_edit_saves_movie_and_cast(self):
        response = self.client.post(reverse("movie_edit", args=[self.movie.pk]), self.data())
        self.assertEqual(response.status_code, 302)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.title, "Updated title")
        self.assertEqual(list(self.movie.cast.all()), [self.replacement])

    def test_gallery_file_is_removed_only_after_commit(self):
        picture = MovieImage.objects.create(movie=self.movie, image=upload("scene.png"))
        storage, name = picture.image.storage, picture.image.name
        with self.captureOnCommitCallbacks(execute=True) as callbacks:
            response = self.client.post(reverse("gallery_delete", args=[self.movie.pk, picture.pk]))
            self.assertEqual(response.status_code, 302)
            self.assertFalse(MovieImage.objects.filter(pk=picture.pk).exists())
            self.assertTrue(storage.exists(name))
        self.assertEqual(len(callbacks), 1)
        self.assertFalse(storage.exists(name))

    def test_gallery_rollback_preserves_record_and_file(self):
        picture = MovieImage.objects.create(movie=self.movie, image=upload("kept.png"))
        storage, name = picture.image.storage, picture.image.name
        with self.captureOnCommitCallbacks(execute=True) as callbacks:
            with self.assertRaises(IntegrityError):
                # An enclosing transaction can still roll back a nested savepoint.
                with transaction.atomic():
                    self.client.post(reverse("gallery_delete", args=[self.movie.pk, picture.pk]))
                    raise IntegrityError("Simulated outer rollback")
        self.assertEqual(callbacks, [])
        self.assertTrue(MovieImage.objects.filter(pk=picture.pk).exists())
        self.assertTrue(storage.exists(name))
