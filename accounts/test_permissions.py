"""LAB — Django Authorization & Permissions.

Four accounts are tested: the Admin (superuser), an Editor (group "Editors"), a Moderator (group "Moderators")
and a Viewer (group "Viewer"), including typing the protected URLs directly in the browser.
"""
from django.contrib.auth.models import Group, Permission, User
from django.core.management import call_command
from django.test import Client
from django.urls import reverse

from core.testutils import MediaTestCase, image_file
from actors.models import Actor
from movies.models import Movie, MovieImage
from reviews.models import Review


def perm(codename, app_label="movies"):
    return Permission.objects.get(content_type__app_label=app_label, codename=codename)


def group_perms(name):
    return {f"{p.content_type.app_label}.{p.codename}" for p in Group.objects.get(name=name).permissions.all()}


class GroupsTests(MediaTestCase):
    def test_groups_have_exactly_the_lab_permissions(self):
        self.assertEqual(group_perms("Editors"), {  # movies and actors only — nothing on reviews
            "movies.view_movie", "movies.add_movie", "movies.change_movie", "movies.delete_movie",
            "actors.view_actor", "actors.add_actor", "actors.change_actor", "actors.delete_actor"})
        self.assertEqual(group_perms("Moderators"), {"reviews.delete_review"})  # no change_review
        self.assertEqual(group_perms("Viewer"), {"movies.view_movie"})
        self.assertFalse(Group.objects.filter(name="Editor").exists())  # renamed to Editors

    def test_sign_up_puts_the_user_in_viewer_only(self):
        self.client.post(reverse("accounts:signup"), {"username": "newbie", "password1": "Strong-pass-2026",
                                                       "password2": "Strong-pass-2026",
                                                       "is_staff": "on", "is_superuser": "on", "groups": "1"})
        user = User.objects.get(username="newbie")
        self.assertEqual(list(user.groups.values_list("name", flat=True)), ["Viewer"])
        self.assertFalse(user.is_staff or user.is_superuser)
        self.assertFalse(user.user_permissions.exists())
        self.assertTrue(user.has_perm("movies.view_movie"))
        self.assertFalse(user.has_perm("movies.add_movie"))

    def test_demo_accounts_command_leaves_the_admin_alone(self):
        admin = self.make_admin("boss")
        before = (admin.password, admin.email, admin.is_superuser)
        call_command("create_demo_users", password="Demo-pass-2026", verbosity=0)
        call_command("create_demo_users", verbosity=0)  # running twice is safe
        admin.refresh_from_db()
        self.assertEqual(before, (admin.password, admin.email, admin.is_superuser))
        for username, group in (("editor_demo", "Editors"), ("moderator_demo", "Moderators"),
                                ("viewer_demo", "Viewer")):
            user = User.objects.get(username=username)
            self.assertEqual(list(user.groups.values_list("name", flat=True)), [group])
            self.assertTrue(user.check_password("Demo-pass-2026"))
            self.assertFalse(user.is_staff or user.is_superuser)


class AccountsTests(MediaTestCase):
    """Admin / Editor / Moderator / Viewer against every protected URL."""

    def setUp(self):
        self.movie = self.make_movie("Protected Movie")
        self.image = MovieImage.objects.create(movie=self.movie, image=image_file("g.png"))
        self.admin = self.make_admin("boss")
        self.editor = User.objects.create_user("ed", password="Editor-pass-2026")
        self.editor.groups.add(Group.objects.get(name="Editors"))
        self.moderator = User.objects.create_user("mo", password="Moder-pass-2026")
        self.moderator.groups.add(Group.objects.get(name="Moderators"))
        self.viewer = User.objects.create_user("vi", password="Viewer-pass-2026")
        self.viewer.groups.add(Group.objects.get(name="Viewer"))
        self.add_url = reverse("movies:movie_create")
        self.edit_url = reverse("movies:movie_edit", args=[self.movie.pk])
        self.delete_url = reverse("movies:movie_delete", args=[self.movie.pk])
        self.actor = self.make_actor("Protected Actor")
        self.actor_urls = (reverse("actors:actor_create"), reverse("actors:actor_edit", args=[self.actor.pk]),
                           reverse("actors:actor_delete", args=[self.actor.pk]))
        self.review = Review.objects.create(movie=self.movie, user=self.viewer, score=2, text="Spoilers everywhere")
        self.review_delete_url = reverse("reviews:delete_review", args=[self.review.pk])

    def as_(self, user):
        self.client.force_login(user)

    def new_movie(self, title):
        return {"title": title, "description": "A story.", "release_year": 2021, "category": "drama",
                "age_rating": "PG", "featured_image": image_file("p.png")}

    def test_admin_can_do_everything(self):
        self.as_(self.admin)
        for url in (self.add_url, self.edit_url, self.delete_url):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.client.post(self.delete_url)
        self.assertFalse(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_editor_manages_movies_and_actors(self):
        self.as_(self.editor)
        self.assertEqual(self.client.get(self.add_url).status_code, 200)
        self.client.post(self.add_url, self.new_movie("Editor Movie"))
        self.assertTrue(Movie.objects.filter(title="Editor Movie").exists())
        self.assertEqual(self.client.get(self.edit_url).status_code, 200)
        self.client.post(reverse("movies:gallery_upload", args=[self.movie.pk]), {"images": [image_file("x.png")]})
        self.assertEqual(self.movie.images.count(), 2)
        for url in self.actor_urls:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.client.post(self.actor_urls[2])
        self.assertFalse(Actor.objects.filter(pk=self.actor.pk).exists())
        self.assertEqual(self.client.get(self.delete_url).status_code, 200)  # confirmation page
        self.client.post(self.delete_url)
        self.assertFalse(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_editor_cannot_delete_reviews(self):
        self.as_(self.editor)
        self.assertEqual(self.client.post(self.review_delete_url).status_code, 403)
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())

    def test_moderator_deletes_reviews_only(self):
        self.as_(self.moderator)
        page = self.client.get(self.movie.get_absolute_url())
        self.assertContains(page, "Delete review")
        self.assertNotContains(page, "Edit Movie")
        self.assertNotContains(page, "Delete Movie")
        self.assertFalse(self.moderator.has_perm("reviews.change_review"))  # cannot edit reviews
        for url in (self.add_url, self.edit_url, self.delete_url, *self.actor_urls):
            self.assertEqual(self.client.get(url).status_code, 403, url)
        self.assertEqual(self.client.get(self.review_delete_url).status_code, 405)  # opening the link deletes nothing
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())
        res = self.client.post(self.review_delete_url)
        self.assertRedirects(res, f"{self.movie.get_absolute_url()}#reviews", fetch_redirect_response=False)
        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())

    def test_review_delete_needs_csrf(self):
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.moderator)
        self.assertEqual(strict.post(self.review_delete_url).status_code, 403)
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())

    def test_viewer_can_only_view(self):
        self.as_(self.viewer)
        self.assertEqual(self.client.get(self.movie.get_absolute_url()).status_code, 200)
        for url in (self.add_url, self.edit_url, self.delete_url):
            self.assertEqual(self.client.get(url).status_code, 403, url)
        self.assertEqual(self.client.post(self.add_url, self.new_movie("Sneaky")).status_code, 403)
        self.assertEqual(self.client.post(self.edit_url, {"title": "Hacked"}).status_code, 403)
        self.assertEqual(self.client.post(self.delete_url).status_code, 403)
        self.assertEqual(self.client.post(reverse("movies:gallery_image_delete", args=[self.image.pk])).status_code, 403)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.title, "Protected Movie")
        self.assertFalse(Movie.objects.filter(title="Sneaky").exists())
        self.assertTrue(MovieImage.objects.filter(pk=self.image.pk).exists())
        for url in self.actor_urls:
            self.assertEqual(self.client.get(url).status_code, 403, url)
        self.assertEqual(self.client.post(self.review_delete_url).status_code, 403)  # even their own review
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())
        res = self.client.get(self.delete_url)
        self.assertContains(res, "Viewer", status_code=403)  # the 403 page explains the account type

    def test_signed_out_visitors_go_to_login(self):
        for url in (self.add_url, self.edit_url, self.delete_url, *self.actor_urls):
            res = self.client.get(url)
            self.assertTrue(res["Location"].startswith(reverse("accounts:login")), url)

    def test_buttons_follow_perms_in_templates(self):
        add_link = f'href="{self.add_url}"'
        expected = {self.admin: (True, True, True, True), self.editor: (True, True, True, False),
                    self.moderator: (False, False, False, True), self.viewer: (False, False, False, False)}
        for user, (can_add, can_edit, can_delete, can_delete_review) in expected.items():
            self.as_(user)
            html = self.client.get(self.movie.get_absolute_url()).content.decode()
            self.assertEqual(add_link in html, can_add, user)
            self.assertEqual("Edit Movie" in html, can_edit, user)
            self.assertEqual("Delete Movie" in html, can_delete, user)
            self.assertEqual("Delete review" in html, can_delete_review, user)
            self.assertEqual(add_link in self.client.get(reverse("movies:movie_list")).content.decode(), can_add)

    def test_header_shows_username_and_account_type(self):
        for user, role in ((self.admin, "Admin"), (self.editor, "Editor"), (self.moderator, "Moderator"),
                           (self.viewer, "Viewer")):
            self.as_(user)
            html = self.client.get(reverse("core:home")).content.decode()
            self.assertIn(f'<span class="name">{user.username}</span>', html)
            self.assertIn(f'role-{role.lower()}">{role}</span>', html)
            self.assertEqual('href="/admin/"' in html, user == self.admin)  # admin tools hidden from others

    def test_single_permission_given_to_one_user(self):
        """A Viewer who receives "movies.delete_movie" directly (not through a group) can delete."""
        self.viewer.user_permissions.add(perm("delete_movie"))
        self.viewer = User.objects.get(pk=self.viewer.pk)  # reload: Django caches permissions per object
        self.assertTrue(self.viewer.has_perm("movies.delete_movie"))
        self.assertFalse(self.viewer.has_perm("movies.add_movie"))
        self.as_(self.viewer)
        self.assertContains(self.client.get(self.movie.get_absolute_url()), "Delete Movie")
        self.client.post(self.delete_url)
        self.assertFalse(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_removing_a_permission_from_a_group_takes_effect(self):
        Group.objects.get(name="Editors").permissions.remove(perm("add_movie"))
        self.as_(self.editor)
        self.assertEqual(self.client.get(self.add_url).status_code, 403)
        self.assertEqual(self.client.get(self.edit_url).status_code, 200)

    def test_changing_the_users_group(self):
        self.viewer.groups.set([Group.objects.get(name="Moderators")])
        self.as_(self.viewer)
        self.client.post(self.review_delete_url)
        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())
        self.viewer.groups.set([Group.objects.get(name="Editors")])
        self.as_(self.viewer)
        self.assertEqual(self.client.get(self.add_url).status_code, 200)

    def test_delete_needs_post_and_csrf(self):
        self.as_(self.admin)
        self.client.get(self.delete_url)  # GET only shows the confirmation page
        self.assertTrue(Movie.objects.filter(pk=self.movie.pk).exists())
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.admin)
        self.assertEqual(strict.post(self.delete_url).status_code, 403)  # no CSRF token -> refused
        self.assertTrue(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_only_the_admin_opens_django_admin(self):
        for user in (self.editor, self.moderator, self.viewer):
            self.as_(user)
            self.assertTrue(self.client.get("/admin/").status_code in (302, 403))
            self.assertEqual(self.client.get("/admin/auth/user/").status_code, 302)
        self.as_(self.admin)
        page = self.client.get("/admin/auth/user/")
        self.assertContains(page, "Groups")
        self.assertContains(page, "Editors")
        self.assertContains(page, "Moderators")
        self.assertEqual(self.client.get(f"/admin/auth/user/{self.editor.pk}/change/").status_code, 200)
        self.assertEqual(self.client.get("/admin/auth/group/").status_code, 200)
