from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from movies.models import Movie, Review


class AuthenticationLabTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.member = User.objects.create_user("member_test", password="StrongPass123!")
        cls.admin = User.objects.create_superuser("admin_test", "admin@example.com", "StrongPass123!")
        cls.movie = Movie.objects.create(
            title="Auth Test Movie", description="A good film with great acting.",
            release_year=2020, category="action", age_rating="PG",
            featured_image="movies/featured/placeholder.jpg",
        )

    def test_register_creates_normal_user(self):
        r = self.client.post(reverse("accounts:register"), {
            "username": "fresh_viewer", "email": "viewer@example.com",
            "password1": "GoodPassword456!", "password2": "GoodPassword456!",
        })
        self.assertRedirects(r, reverse("main:home"))
        u = get_user_model().objects.get(username="fresh_viewer")
        self.assertFalse(u.is_staff)
        self.assertFalse(u.is_superuser)
        self.assertEqual(int(self.client.session["_auth_user_id"]), u.pk)

    def test_login_and_logout_are_available(self):
        r = self.client.post(reverse("accounts:login"), {
            "username": "member_test", "password": "StrongPass123!",
        })
        self.assertEqual(r.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)
        r = self.client.post(reverse("accounts:logout"))
        self.assertEqual(r.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_guest_cannot_post_review_even_directly(self):
        url = reverse("movies:detail", args=[self.movie.pk])
        self.assertContains(self.client.get(url), "register")
        resp = self.client.post(url, {"score": 5, "text": "Excellent review text"})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Review.objects.count(), 0)

    def test_member_review_is_linked_to_account(self):
        self.client.force_login(self.member)
        url = reverse("movies:detail", args=[self.movie.pk])
        r = self.client.post(url, {"score": 5, "text": "Very enjoyable movie indeed"})
        self.assertEqual(r.status_code, 302)
        review = Review.objects.get(movie=self.movie)
        self.assertEqual(review.user_id, self.member.pk)
        self.assertEqual(review.score, 5)
        self.assertContains(self.client.get(url), self.member.username)

    def test_admin_only_movie_crud_and_gallery(self):
        from movies.models import MovieImage
        restricted = [
            reverse("movies:add"),
            reverse("movies:edit", args=[self.movie.pk]),
            reverse("movies:delete", args=[self.movie.pk]),
            reverse("movies:gallery_add", args=[self.movie.pk]),
        ]
        picture = MovieImage.objects.create(movie=self.movie, image="movies/gallery/test.jpg")
        restricted.append(reverse("movies:gallery_remove", args=[picture.pk]))
        for url in restricted:
            with self.subTest(url=url, who="anonymous"):
                self.client.logout()
                self.assertEqual(self.client.get(url).status_code, 302)
            with self.subTest(url=url, who="member"):
                self.client.force_login(self.member)
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(self.admin)
        for url in restricted[:3]:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.post(restricted[3]).status_code, 200)  # invalid upload, allowed view
        self.assertEqual(Review.objects.count(), 0)

    def test_actor_crud_restricted_too(self):
        from actors.models import Actor
        actor = Actor.objects.create(name="Actor Test", bio="A test actor.", avatar="actors/test.jpg")
        for url in [reverse("actors:add"), reverse("actors:edit", args=[actor.pk]), reverse("actors:delete", args=[actor.pk])]:
            self.client.force_login(self.member)
            self.assertEqual(self.client.get(url).status_code, 403)
            self.client.force_login(self.admin)
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_legacy_reviews_preserved_without_user(self):
        review = Review.objects.create(movie=self.movie, text="Old imported review", score=3)
        self.assertIsNone(review.user_id)
        self.assertContains(self.client.get(reverse("movies:detail", args=[self.movie.pk])), "Legacy review")
