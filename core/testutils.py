"""Helpers shared by the tests of all four apps."""
import io
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from actors.models import Actor, Director
from movies.models import Movie


def image_file(name="poster.png", size=(60, 90), color=(139, 92, 246)):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


class MediaTestCase(TestCase):
    """Every test writes uploads into a temporary MEDIA_ROOT that is removed afterwards."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp()
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    # --- users -------------------------------------------------------------------------------------------
    def make_admin(self, username="admin"):
        """The site admin (is_staff): the only one allowed to add / edit / delete movies and actors."""
        return User.objects.create_user(username, password="Admin-pass-123", is_staff=True)

    def make_member(self, username="sara"):
        """A regular signed-up user: can rate and review, cannot change the catalogue."""
        return User.objects.create_user(username, password="Member-pass-123")

    def login_admin(self):
        self.admin = self.make_admin()
        self.client.force_login(self.admin)
        return self.admin

    def login_member(self, username="sara"):
        self.member = self.make_member(username)
        self.client.force_login(self.member)
        return self.member

    def make_actor(self, name="Ryan Cole", bio="An actor."):
        return Actor.objects.create(name=name, bio=bio, avatar=image_file("a.png", (40, 40)))

    def make_director(self, name="Helena Voss"):
        return Director.objects.create(name=name, bio="A director.")

    def make_movie(self, title="Beyond the Light", category=Movie.Category.SCI_FI, age=Movie.AgeRating.AGE_13,
                   year=2024, cast=()):
        movie = Movie.objects.create(title=title, description="A story.", release_year=year, category=category,
                                     age_rating=age, featured_image=image_file())
        movie.cast.set(cast)
        return movie
