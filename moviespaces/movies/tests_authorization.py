"""Django authorization lab: permissions & groups, not is_staff-only gates."""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import TestCase
from django.urls import reverse

from actors.models import Actor
from movies.models import Movie, Review


class AuthorizationLabTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.user = User.objects.create_user(username="regular_authz", password="test-pass-8732")
        cls.staff_without_permission = User.objects.create_user(
            username="staff_no_perm", password="test-pass-8732", is_staff=True
        )
        cls.superuser = User.objects.create_superuser(
            username="super_authz", email="super@example.com", password="test-pass-8732"
        )
        cls.actor = Actor.objects.create(
            name="Authorization Actor", bio="A testing actor biography.",
            avatar="actors/avatars/test.jpg"
        )
        cls.movie = Movie.objects.create(
            title="Authorization Film", description="A movie created for permission checks.",
            release_year=2020, category="action", age_rating="PG",
            featured_image="movies/featured/test.jpg"
        )
        cls.review = Review.objects.create(
            movie=cls.movie, user=cls.user, score=4, text="A perfectly good review."
        )

    def grant(self, user, app_label, codename, via_group=False):
        permission = Permission.objects.get(
            content_type__app_label=app_label, codename=codename
        )
        if via_group:
            group, _ = Group.objects.get_or_create(name="MovieSpace test group")
            group.permissions.add(permission)
            user.groups.add(group)
        else:
            user.user_permissions.add(permission)
        user = get_user_model().objects.get(pk=user.pk)
        return user

    def test_anonymous_redirect_and_regular_user_forbidden(self):
        url = reverse("movies:add")
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_staff_without_specific_permission_cannot_manage_movie(self):
        self.client.force_login(self.staff_without_permission)
        self.assertEqual(self.client.get(reverse("movies:add")).status_code, 403)
        self.assertEqual(self.client.get(reverse("movies:edit", args=[self.movie.pk])).status_code, 403)

    def test_add_movie_permission_does_not_imply_change_or_delete(self):
        user = self.grant(self.user, "movies", "add_movie")
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("movies:add")).status_code, 200)
        self.assertEqual(self.client.get(reverse("movies:edit", args=[self.movie.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("movies:delete", args=[self.movie.pk])).status_code, 403)

    def test_group_allows_edit_movie_without_other_model_permissions(self):
        user = self.grant(self.user, "movies", "change_movie", via_group=True)
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("movies:edit", args=[self.movie.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("movies:add")).status_code, 403)
        self.assertEqual(self.client.get(reverse("actors:edit", args=[self.actor.pk])).status_code, 403)

    def test_actor_permission_is_separate_from_movie_permission(self):
        user = self.grant(self.user, "actors", "change_actor")
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("actors:edit", args=[self.actor.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("movies:edit", args=[self.movie.pk])).status_code, 403)

    def test_review_deletion_requires_exact_permission_and_post(self):
        url = reverse("movies:review_delete", args=[self.review.pk])
        self.assertEqual(self.client.post(url).status_code, 302)
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())
        user = self.grant(self.user, "movies", "delete_review", via_group=True)
        self.client.force_login(user)
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url).status_code, 302)
        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())
        self.assertTrue(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_every_signed_in_user_can_still_post_review(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("movies:detail", args=[self.movie.pk]),
            {"score": "5", "text": "A great authorization lab movie."}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Review.objects.filter(movie=self.movie, user=self.user, score=5).exists())

    def test_superuser_keeps_full_management_access(self):
        self.client.force_login(self.superuser)
        self.assertEqual(self.client.get(reverse("movies:add")).status_code, 200)
        self.assertEqual(self.client.get(reverse("actors:add")).status_code, 200)
        self.assertEqual(self.client.get(reverse("movies:edit", args=[self.movie.pk])).status_code, 200)
