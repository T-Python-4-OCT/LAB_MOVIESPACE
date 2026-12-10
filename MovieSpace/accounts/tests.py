from datetime import date
from unittest import mock

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from actors.models import Actor
from movies.models import Bookmark, Movie

from .models import Profile


class ProfileTests(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(title="Night Shift", description="Scary.", release_year=2024,
                                          category="horror", age_rating="16+")
        self.member = User.objects.create_user("member", password="test-pass-123")
        Profile.objects.create(user=self.member, city="Riyadh", bio="I love horror.")

    def signup(self):
        return self.client.post(reverse("accounts:signup"), {
            "username": "newfan", "email": "", "password1": "Strong-pass-987", "password2": "Strong-pass-987",
        })

    def test_signup_creates_a_profile(self):
        self.signup()
        self.assertTrue(Profile.objects.filter(user__username="newfan").exists())

    def test_signup_is_rolled_back_when_the_profile_fails(self):
        with mock.patch("accounts.views.Profile.objects.create", side_effect=RuntimeError("db down")):
            with self.assertRaises(RuntimeError):
                self.signup()
        self.assertFalse(User.objects.filter(username="newfan").exists())

    def test_profile_page_shows_details_reviews_and_favorites(self):
        Bookmark.objects.create(user=self.member, movie=self.movie)
        self.movie.reviews.create(user=self.member, score=5, text="Loved it")
        response = self.client.get(reverse("accounts:profile", args=["member"]))
        self.assertContains(response, "Riyadh")
        self.assertContains(response, "I love horror.")
        self.assertContains(response, "Loved it")
        self.assertContains(response, "Night Shift")
        self.assertNotContains(response, "Edit profile")

    def test_owner_can_update_user_and_profile_together(self):
        self.client.force_login(self.member)
        response = self.client.post(reverse("accounts:profile_edit"), {
            "first_name": "Morad", "last_name": "Mosa", "email": "m@example.com",
            "bio": "New bio", "city": "Jeddah", "birth_date": "2000-05-01", "favorite_category": "drama",
        })
        self.assertRedirects(response, reverse("accounts:profile", args=["member"]))
        self.member.refresh_from_db()
        self.assertEqual(self.member.first_name, "Morad")
        self.assertEqual(self.member.profile.city, "Jeddah")
        self.assertEqual(self.member.profile.birth_date, date(2000, 5, 1))

    def test_invalid_profile_does_not_save_the_user_form(self):
        self.client.force_login(self.member)
        self.client.post(reverse("accounts:profile_edit"), {
            "first_name": "Changed", "last_name": "", "email": "", "birth_date": "2999-01-01",
        })
        self.member.refresh_from_db()
        self.assertEqual(self.member.first_name, "")

    def test_edit_needs_login(self):
        response = self.client.get(reverse("accounts:profile_edit"))
        self.assertIn(reverse("accounts:login"), response.url)


class BookmarkTests(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(title="Night Shift", description="Scary.", release_year=2024,
                                          category="horror", age_rating="16+")
        self.member = User.objects.create_user("member", password="test-pass-123")

    def toggle(self):
        return self.client.post(reverse("movies:favorite_toggle", args=[self.movie.id]))

    def test_logged_in_favorites_are_saved_to_the_account(self):
        self.client.force_login(self.member)
        self.toggle()
        self.assertTrue(Bookmark.objects.filter(user=self.member, movie=self.movie).exists())
        self.assertContains(self.client.get(reverse("movies:favorites")), "Night Shift")
        self.toggle()
        self.assertFalse(Bookmark.objects.exists())

    def test_guest_favorites_move_to_the_account_on_login(self):
        self.toggle()
        self.assertFalse(Bookmark.objects.exists())
        self.client.post(reverse("accounts:login"), {"username": "member", "password": "test-pass-123"})
        self.assertTrue(Bookmark.objects.filter(user=self.member, movie=self.movie).exists())


class GroupPermissionTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import Group
        self.movie = Movie.objects.create(title="Night Shift", description="Scary.", release_year=2024,
                                          category="horror", age_rating="16+")
        self.actor = Actor.objects.create(name="Lena Hart", bio="Actor.")
        self.author = User.objects.create_user("author", password="test-pass-123")
        self.review = self.movie.reviews.create(user=self.author, score=4, text="Nice")
        self.editor = User.objects.create_user("editor", password="test-pass-123")
        self.editor.groups.add(Group.objects.get(name="Editors"))
        self.moderator = User.objects.create_user("moderator", password="test-pass-123")
        self.moderator.groups.add(Group.objects.get(name="Moderators"))

    def test_groups_have_only_their_permissions(self):
        self.assertTrue(self.editor.has_perms(["movies.view_movie", "movies.add_movie", "movies.change_movie", "movies.delete_movie",
                                               "actors.view_actor", "actors.add_actor", "actors.change_actor", "actors.delete_actor"]))
        self.assertFalse(self.editor.has_perm("movies.delete_review"))
        self.assertTrue(self.moderator.has_perm("movies.delete_review"))
        self.assertFalse(self.moderator.has_perm("movies.change_review"))
        self.assertFalse(self.moderator.has_perm("movies.change_movie"))

    def test_editor_can_manage_movies_and_actors(self):
        self.client.force_login(self.editor)
        for url in [reverse("movies:movie_create"), reverse("movies:movie_update", args=[self.movie.id]),
                    reverse("movies:movie_delete", args=[self.movie.id]), reverse("actors:actor_create"),
                    reverse("actors:actor_update", args=[self.actor.id]), reverse("actors:actor_delete", args=[self.actor.id])]:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.client.post(reverse("actors:actor_delete", args=[self.actor.id]))
        self.assertFalse(Actor.objects.exists())
        page = self.client.get(reverse("movies:movie_detail", args=[self.movie.id]))
        self.assertNotContains(page, "Delete review")

    def test_editor_cannot_delete_reviews(self):
        self.client.force_login(self.editor)
        self.client.post(reverse("movies:review_delete", args=[self.movie.id, self.review.id]))
        self.assertTrue(self.movie.reviews.exists())

    def test_moderator_can_delete_reviews_only(self):
        self.client.force_login(self.moderator)
        page = self.client.get(reverse("movies:movie_detail", args=[self.movie.id]))
        self.assertContains(page, "Delete review")
        self.assertNotContains(page, reverse("movies:movie_update", args=[self.movie.id]))
        self.assertRedirects(self.client.get(reverse("actors:actor_create")), reverse("actors:actor_list"))
        self.client.post(reverse("movies:review_delete", args=[self.movie.id, self.review.id]))
        self.assertFalse(self.movie.reviews.exists())

    def test_regular_member_cannot_add_actors(self):
        self.client.force_login(self.author)
        self.assertRedirects(self.client.get(reverse("actors:actor_create")), reverse("actors:actor_list"))
