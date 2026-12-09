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


class ProfileLabTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.alice = User.objects.create_user("alice_profiles", password="StrongPass123!", first_name="Alice", last_name="Smith")
        cls.bob = User.objects.create_user("bob_profiles", password="StrongPass123!")
        cls.movie = Movie.objects.create(
            title="Profile Test Film", description="A fascinating film",
            release_year=2019, category="drama", age_rating="PG",
            featured_image="movies/featured/test.jpg",
        )
        cls.other = Movie.objects.create(
            title="Another Profile Film", description="Another good film",
            release_year=2018, category="action", age_rating="PG",
            featured_image="movies/featured/test2.jpg",
        )

    def test_one_to_one_profile_auto_created_for_each_new_user(self):
        from accounts.models import Profile
        self.assertEqual(self.alice.profile.user, self.alice)
        self.assertEqual(Profile.objects.filter(user=self.alice).count(), 1)

    def test_profile_redirects_guest_to_login(self):
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_profile_form_updates_only_own_first_last_bio(self):
        self.client.force_login(self.alice)
        response = self.client.post(reverse("accounts:profile_edit"), {
            "first_name": "Alicia", "last_name": "Jones", "bio": "Movie enthusiast!",
        })
        self.assertRedirects(response, reverse("accounts:profile"))
        self.alice.refresh_from_db()
        self.assertEqual(self.alice.first_name, "Alicia")
        self.assertEqual(self.alice.last_name, "Jones")
        self.assertEqual(self.alice.profile.bio, "Movie enthusiast!")
        self.bob.refresh_from_db()
        self.assertEqual(self.bob.first_name, "")

    def test_favorite_requires_login_and_post(self):
        url = reverse("accounts:toggle_favorite", args=[self.movie.id])
        self.assertEqual(self.client.post(url).status_code, 302)
        self.client.force_login(self.alice)
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertFalse(self.alice.profile.favorite_movies.exists())

    def test_favorite_toggle_keeps_users_separate(self):
        url = reverse("accounts:toggle_favorite", args=[self.movie.id])
        self.client.force_login(self.alice)
        self.assertRedirects(self.client.post(url), reverse("movies:detail", args=[self.movie.id]))
        self.assertTrue(self.alice.profile.favorite_movies.filter(pk=self.movie.pk).exists())
        self.client.force_login(self.bob)
        self.assertNotContains(self.client.get(reverse("accounts:profile")), self.movie.title)
        self.client.force_login(self.alice)
        self.client.post(url)
        self.assertFalse(self.alice.profile.favorite_movies.exists())

    def test_profile_lists_only_owners_reviews_and_favorites(self):
        Review.objects.create(movie=self.movie, user=self.alice, text="Loved the story!", score=5)
        Review.objects.create(movie=self.other, user=self.bob, text="Different review", score=3)
        self.alice.profile.favorite_movies.add(self.movie)
        self.client.force_login(self.alice)
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(len(response.context["reviews"]), 1)
        self.assertEqual(response.context["reviews"][0].user, self.alice)
        self.assertEqual(list(response.context["favorites"]), [self.movie])
        self.assertContains(response, "Loved the story!")
        self.assertNotContains(response, "Different review")

    def test_movie_details_show_correct_favorite_status(self):
        self.client.force_login(self.alice)
        url = reverse("movies:detail", args=[self.movie.pk])
        self.assertFalse(self.client.get(url).context["is_favorite"])
        self.alice.profile.favorite_movies.add(self.movie)
        self.assertTrue(self.client.get(url).context["is_favorite"])
