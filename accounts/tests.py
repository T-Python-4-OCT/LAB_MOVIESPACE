"""LAB — Django Authentication:
1. sign up new users and sign in / sign out,
2. every review belongs to the user who wrote it,
3. add / edit / delete movie are for the Admin only,
4. only signed-in users can review and rate; visitors see an invitation to sign up.
"""
from django.contrib.auth.models import User
from django.urls import reverse

from core.testutils import MediaTestCase, image_file
from movies.models import Movie, MovieImage
from reviews.models import Review


class SignUpAndLoginTests(MediaTestCase):
    def test_sign_up_creates_a_regular_user_and_signs_them_in(self):
        movie = self.make_movie()
        res = self.client.post(reverse("accounts:signup"), {
            "username": "noura", "email": "noura@example.com", "password1": "Strong-pass-2026",
            "password2": "Strong-pass-2026", "next": movie.get_absolute_url()})
        self.assertRedirects(res, movie.get_absolute_url())
        user = User.objects.get(username="noura")
        self.assertFalse(user.is_staff)  # signing up never makes an admin
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)
        page = self.client.get(movie.get_absolute_url())
        self.assertContains(page, "noura")
        self.assertContains(page, "Sign out")

    def test_sign_up_errors_are_shown(self):
        res = self.client.post(reverse("accounts:signup"), {"username": "x", "password1": "Strong-pass-2026",
                                                             "password2": "different-2026"})
        self.assertEqual(res.status_code, 200)
        self.assertFalse(User.objects.filter(username="x").exists())
        self.assertContains(res, "didn’t match")

    def test_login_and_logout(self):
        self.make_member("sara")
        bad = self.client.post(reverse("accounts:login"), {"username": "sara", "password": "wrong"})
        self.assertContains(bad, "Wrong username or password.")
        self.assertNotIn("_auth_user_id", self.client.session)
        res = self.client.post(reverse("accounts:login"), {"username": "sara", "password": "Member-pass-123"})
        self.assertRedirects(res, reverse("core:home"))
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)  # logout is POST only
        self.client.post(reverse("accounts:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_next_never_leaves_the_site(self):
        self.make_member("sara")
        res = self.client.post(reverse("accounts:login") + "?next=https://evil.example.com/",
                               {"username": "sara", "password": "Member-pass-123"})
        self.assertRedirects(res, reverse("core:home"))
        res = self.client.post(reverse("accounts:signup"), {"username": "ali", "password1": "Strong-pass-2026",
                                                             "password2": "Strong-pass-2026",
                                                             "next": "https://evil.example.com/"})
        self.assertRedirects(res, reverse("core:home"))

    def test_header_shows_sign_in_for_visitors(self):
        res = self.client.get(reverse("core:home"))
        self.assertContains(res, reverse("accounts:login"))
        self.assertNotContains(res, "Sign out")


class ReviewsBelongToUsersTests(MediaTestCase):
    def setUp(self):
        self.movie = self.make_movie()
        self.url = reverse("reviews:add_review", args=[self.movie.pk])

    def test_review_is_saved_with_its_author(self):
        member = self.login_member("sara")
        self.client.post(self.url, {"score": 4, "text": "Loved the music."})
        review = Review.objects.get()
        self.assertEqual(review.user, member)
        page = self.client.get(self.movie.get_absolute_url())
        self.assertContains(page, "sara")
        self.assertContains(page, "(you)")
        self.assertEqual(list(member.reviews.all()), [review])

    def test_author_cannot_be_faked_from_the_form(self):
        self.make_member("victim")
        member = self.login_member("sara")
        self.client.post(self.url, {"score": 5, "text": "Great!", "user": User.objects.get(username="victim").pk})
        self.assertEqual(Review.objects.get().user, member)

    def test_old_reviews_without_a_user_still_show(self):
        Review.objects.create(movie=self.movie, score=3, text="Written before accounts existed")
        res = self.client.get(self.movie.get_absolute_url())
        self.assertContains(res, "Visitor")
        self.assertContains(res, "Written before accounts existed")


class VisitorsCannotReviewTests(MediaTestCase):
    def setUp(self):
        self.movie = self.make_movie()

    def test_visitor_sees_an_invitation_instead_of_the_form(self):
        res = self.client.get(self.movie.get_absolute_url())
        self.assertContains(res, "Want to rate this movie or share your review?")
        self.assertContains(res, reverse("accounts:signup"))
        self.assertNotContains(res, 'id="review-form"')
        self.assertNotContains(res, "data-open-rate")
        self.assertIsNone(res.context["review_form"])

    def test_visitor_post_is_refused_and_sent_to_login(self):
        res = self.client.post(reverse("reviews:add_review", args=[self.movie.pk]), {"score": 5, "text": "Hacked"})
        self.assertEqual(res.status_code, 302)
        self.assertTrue(res["Location"].startswith(reverse("accounts:login")))
        self.assertIn("next=", res["Location"])
        self.assertFalse(Review.objects.exists())

    def test_signed_in_user_gets_the_form(self):
        self.login_member()
        res = self.client.get(self.movie.get_absolute_url())
        self.assertContains(res, 'id="review-form"')
        self.assertNotContains(res, "Want to rate this movie or share your review?")


class AdminOnlyTests(MediaTestCase):
    def setUp(self):
        self.actor = self.make_actor()
        self.movie = self.make_movie(cast=[self.actor])
        self.image = MovieImage.objects.create(movie=self.movie, image=image_file("g.png"))
        self.get_urls = [reverse("movies:movie_create"), reverse("movies:movie_edit", args=[self.movie.pk]),
                         reverse("movies:movie_delete", args=[self.movie.pk]), reverse("actors:actor_create"),
                         reverse("actors:actor_edit", args=[self.actor.pk]),
                         reverse("actors:actor_delete", args=[self.actor.pk])]
        self.post_urls = [reverse("movies:gallery_upload", args=[self.movie.pk]),
                          reverse("movies:gallery_image_delete", args=[self.image.pk])]

    def test_visitors_are_sent_to_login(self):
        for url in self.get_urls:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 302, url)
            self.assertTrue(res["Location"].startswith(reverse("accounts:login")), url)
        self.client.post(reverse("movies:movie_delete", args=[self.movie.pk]))
        self.assertTrue(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_regular_users_are_refused(self):
        self.login_member()
        for url in self.get_urls + self.post_urls:
            method = self.client.post if url in self.post_urls else self.client.get
            self.assertEqual(method(url).status_code, 403, url)
        res = self.client.post(reverse("movies:movie_delete", args=[self.movie.pk]))
        self.assertContains(res, "have permission for this.", status_code=403)
        self.assertTrue(Movie.objects.filter(pk=self.movie.pk).exists())
        self.assertTrue(MovieImage.objects.filter(pk=self.image.pk).exists())
        self.client.post(reverse("movies:movie_create"), {"title": "Sneaky", "description": "x", "release_year": 2020,
                                                          "category": "drama", "age_rating": "PG"})
        self.assertFalse(Movie.objects.filter(title="Sneaky").exists())

    def test_admin_can_add_edit_and_delete(self):
        self.login_admin()
        for url in self.get_urls:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.client.post(reverse("movies:movie_delete", args=[self.movie.pk]))
        self.assertFalse(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_buttons_are_only_shown_to_the_admin(self):
        pages = [reverse("core:home"), reverse("movies:movie_list"), self.movie.get_absolute_url(),
                 self.actor.get_absolute_url(), reverse("actors:actor_list")]
        create_link = f'href="{reverse("movies:movie_create")}"'
        for who in ("visitor", "member"):
            if who == "member":
                self.login_member()
            for url in pages:
                html = self.client.get(url).content.decode()
                self.assertNotIn(create_link, html, (who, url))
                self.assertNotIn("Edit Movie", html, (who, url))
                self.assertNotIn("Delete Movie", html, (who, url))
                self.assertNotIn("Edit Actor", html, (who, url))
        self.client.logout()
        self.login_admin()
        detail = self.client.get(self.movie.get_absolute_url()).content.decode()
        for text in ("Edit Movie", "Delete Movie", "Manage gallery", create_link):
            self.assertIn(text, detail)
