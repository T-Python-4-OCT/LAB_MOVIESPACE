import json

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse

from movies.models import Bookmark, Movie


class ProfileBookmarkTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("viewer")
        self.other = get_user_model().objects.create_user("another")
        self.movie = Movie.objects.create(title="Saved film", description="Story", release_year=2025,
                                          category="Drama", age_rating="PG", featured_image="movies/test.jpg")
        self.client.force_login(self.user)

    def save(self, saved=True, **extra):
        return self.client.post(reverse("bookmarks"), json.dumps({"movie_id": self.movie.pk, "saved": saved, **extra}), content_type="application/json")

    def test_profile_updates_only_self_and_never_privileges(self):
        response = self.client.post(reverse("profile"), {
            "username": "newviewer", "first_name": "First", "last_name": "Last",
            "email": "viewer@example.com", "is_staff": "true", "is_superuser": "true", "id": self.other.pk,
        })
        self.assertRedirects(response, reverse("profile"))
        self.user.refresh_from_db()
        self.other.refresh_from_db()
        self.assertEqual(self.user.username, "newviewer")
        self.assertEqual(self.user.first_name, "First")
        self.assertFalse(self.user.is_staff)
        self.assertFalse(self.user.is_superuser)
        self.assertEqual(self.other.username, "another")

    def test_profile_rejects_duplicate_username_and_invalid_email(self):
        response = self.client.post(reverse("profile"), {"username": "another", "email": "bad"})
        self.assertTrue(response.context["form"].errors)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "viewer")

    def test_bookmark_is_idempotent_and_owned_by_current_user(self):
        self.assertEqual(self.save(user_id=self.other.pk).status_code, 200)
        self.save()
        self.assertEqual(Bookmark.objects.count(), 1)
        self.assertEqual(Bookmark.objects.get().user, self.user)
        self.assertEqual(self.client.get(reverse("bookmarks")).json()["saved"], [str(self.movie.pk)])
        self.assertContains(self.client.get(reverse("watchlist")), self.movie.title)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("bookmarks")).json()["saved"], [])
        self.assertEqual(list(self.client.get(reverse("watchlist")).context["movies"]), [])
        self.save(False)
        self.assertTrue(Bookmark.objects.filter(user=self.user).exists())
        self.client.force_login(self.user)
        self.save(False)
        self.save(False)
        self.assertFalse(Bookmark.objects.exists())

    def test_bookmarks_survive_new_session_and_get_is_read_only(self):
        self.save()
        new_browser = Client()
        new_browser.force_login(self.user)
        response = new_browser.get(reverse("bookmarks"), {"movie_id": self.movie.pk, "saved": False})
        self.assertEqual(response.json()["saved"], [str(self.movie.pk)])

    def test_bookmark_unique_constraint_and_cascade(self):
        self.save()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Bookmark.objects.create(user=self.user, movie=self.movie)
        self.movie.delete()
        self.assertFalse(Bookmark.objects.exists())

    def test_guests_cannot_modify_profile_or_database_bookmarks(self):
        self.client.logout()
        for name in ("profile", "bookmarks"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 302)
            self.assertEqual(self.client.post(reverse(name), {}).status_code, 302)
        self.assertFalse(Bookmark.objects.exists())

    def test_malformed_bookmarks_are_rejected_and_csrf_is_required(self):
        for data in ("{", "[]", '{"movie_id": 1, "saved": "yes"}'):
            self.assertEqual(self.client.post(reverse("bookmarks"), data, content_type="application/json").status_code, 400)
        missing = self.client.post(reverse("bookmarks"), json.dumps({"movie_id": 999999, "saved": True}), content_type="application/json")
        self.assertEqual(missing.status_code, 404)
        secure = Client(enforce_csrf_checks=True)
        secure.force_login(self.user)
        self.assertEqual(secure.post(reverse("bookmarks"), "{}", content_type="application/json").status_code, 403)
        self.assertEqual(secure.post(reverse("profile"), {"username": "changed"}).status_code, 403)
