from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from actors.models import Actor
from movies.models import Movie, MovieImage, Review
from movies.tests import upload


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class AuthenticationTests(TestCase):
    password = "Cinema-River!2026"

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        storage = override_settings(MEDIA_ROOT=folder.name)
        storage.enable()
        self.addCleanup(storage.disable)
        self.member = get_user_model().objects.create_user("member", password=self.password)
        self.admin = get_user_model().objects.create_user("administrator", password=self.password, is_staff=True)
        self.movie = Movie.objects.create(
            title="A film", description="A story.", release_year=2025,
            category="Drama", age_rating="PG", featured_image="movies/test.jpg",
        )
        self.detail = reverse("movie_detail", args=[self.movie.pk])

    def test_registration_creates_only_a_regular_user_and_logs_them_in(self):
        response = self.client.post(reverse("register"), {
            "username": "new_viewer", "password1": self.password,
            "password2": self.password, "is_staff": "1", "is_superuser": "1",
            "next": self.detail + "#write-review",
        })
        self.assertRedirects(response, self.detail + "#write-review", fetch_redirect_response=False)
        user = get_user_model().objects.get(username="new_viewer")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertNotEqual(user.password, self.password)
        self.assertTrue(user.check_password(self.password))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_registration_validates_duplicate_user_and_passwords(self):
        before = get_user_model().objects.count()
        for values in [
            {"username": "member", "password1": self.password, "password2": self.password},
            {"username": "new_person", "password1": self.password, "password2": "different"},
            {"username": "new_person", "password1": "12345678", "password2": "12345678"},
        ]:
            with self.subTest(values=values["username"]):
                response = self.client.post(reverse("register"), values)
                self.assertTrue(response.context["form"].errors)
        self.assertEqual(get_user_model().objects.count(), before)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_accepts_valid_credentials_and_rejects_inactive_users(self):
        response = self.client.post(reverse("login"), {
            "username": self.member.username, "password": self.password, "next": self.detail,
        })
        self.assertRedirects(response, self.detail)
        self.client.logout()
        response = self.client.post(reverse("login"), {"username": "member", "password": "wrong"})
        self.assertTrue(response.context["form"].errors)
        self.member.is_active = False
        self.member.save()
        response = self.client.post(reverse("login"), {"username": "member", "password": self.password})
        self.assertTrue(response.context["form"].errors)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_external_and_auth_loop_redirects_are_rejected(self):
        for destination in ["https://example.org/", "//example.org/", reverse("login")]:
            response = self.client.post(reverse("login"), {
                "username": "member", "password": self.password, "next": destination,
            })
            self.assertRedirects(response, reverse("home"))
            self.client.logout()
        response = self.client.post(reverse("register"), {
            "username": "another_viewer", "password1": self.password,
            "password2": self.password, "next": "https://example.org/",
        })
        self.assertRedirects(response, reverse("home"))

    def test_logout_is_post_only_and_ends_the_session(self):
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_authentication_forms_and_logout_require_csrf(self):
        guarded = Client(enforce_csrf_checks=True)
        for name in ("login", "register", "logout"):
            self.assertEqual(guarded.post(reverse(name), {}).status_code, 403)
        guarded.get(reverse("register"))
        response = guarded.post(reverse("register"), {
            "username": "csrf_viewer", "password1": self.password, "password2": self.password,
            "csrfmiddlewaretoken": guarded.cookies["csrftoken"].value,
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn("_auth_user_id", guarded.session)
        self.assertEqual(guarded.post(reverse("logout"), {}).status_code, 403)
        self.assertEqual(guarded.post(reverse("logout"), {
            "csrfmiddlewaretoken": guarded.cookies["csrftoken"].value,
        }).status_code, 302)
        self.assertNotIn("_auth_user_id", guarded.session)

    def test_guest_can_browse_but_is_invited_to_register_instead_of_review_form(self):
        for name in ("home", "movie_list", "actor_list", "top_movies"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        response = self.client.get(self.detail)
        self.assertContains(response, "Sign in or create an account to add a review and rate this film.")
        self.assertNotContains(response, 'name="score"')
        self.assertNotContains(response, reverse("movie_edit", args=[self.movie.pk]))
        self.assertNotContains(self.client.get(reverse("movie_list")), reverse("movie_add"))
        response = self.client.post(self.detail, {"score": 5, "text": "Anonymous review"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith(reverse("login") + "?next="))
        self.assertFalse(Review.objects.exists())

    def test_signed_in_review_uses_actual_author_ignoring_submitted_user_id(self):
        self.client.force_login(self.member)
        response = self.client.post(self.detail, {
            "score": 4, "text": "My opinion", "user": self.admin.pk,
        }, follow=True)
        review = Review.objects.get()
        self.assertEqual(review.user_id, self.member.pk)
        self.assertEqual(response.context["movie"].average_score, 4)
        self.assertContains(response, self.member.username)
        self.assertContains(self.client.get(reverse("home")), self.member.username)
        self.assertContains(response, 'name="score"')

    def test_bad_review_does_not_create_a_rating(self):
        self.client.force_login(self.member)
        for score in (0, 6, "bad"):
            response = self.client.post(self.detail, {"score": score, "text": "Opinion"})
            self.assertTrue(response.context["form"].errors)
        self.assertFalse(Review.objects.exists())

    def test_non_admin_cannot_manage_movies_or_gallery_using_direct_requests(self):
        picture = MovieImage.objects.create(movie=self.movie, image="gallery/test.jpg")
        operations = [("movie_add", []), ("movie_edit", [self.movie.pk]),
                      ("movie_delete", [self.movie.pk]), ("gallery_add", [self.movie.pk]),
                      ("gallery_delete", [self.movie.pk, picture.pk])]
        for signed_in in (False, True):
            if signed_in:
                self.client.force_login(self.member)
            for name, args in operations:
                with self.subTest(name=name, signed_in=signed_in):
                    response = self.client.post(reverse(name, args=args), {"title": "Tampered"})
                    self.assertEqual(response.status_code, 403 if signed_in else 302)
            for name, args in operations[:3]:
                self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 403 if signed_in else 302)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.title, "A film")
        self.assertTrue(MovieImage.objects.filter(pk=picture.pk).exists())
        self.assertEqual(Movie.objects.count(), 1)

    def test_admin_can_manage_movies_and_see_management_controls(self):
        self.client.force_login(self.admin)
        for name, args in [("movie_add", []), ("movie_edit", [self.movie.pk]), ("movie_delete", [self.movie.pk])]:
            self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200)
        self.assertContains(self.client.get(reverse("movie_list")), reverse("movie_add"))
        self.assertContains(self.client.get(self.detail), reverse("movie_edit", args=[self.movie.pk]))
        response = self.client.post(reverse("movie_add"), {
            "title": "Admin film", "description": "New story", "release_year": 2025,
            "category": "Drama", "age_rating": "PG", "featured_image": upload(),
        })
        self.assertEqual(response.status_code, 302)
        created = Movie.objects.get(title="Admin film")
        self.assertEqual(self.client.post(reverse("movie_delete", args=[created.pk])).status_code, 302)
        self.assertFalse(Movie.objects.filter(pk=created.pk).exists())

    def test_legacy_reviews_and_average_are_preserved(self):
        Review.objects.create(movie=self.movie, user=None, text="An old review", score=2)
        self.client.force_login(self.member)
        self.client.post(self.detail, {"text": "A new review", "score": 4})
        response = self.client.get(self.detail)
        self.assertContains(response, "Legacy review")
        self.assertEqual(response.context["movie"].average_score, 3)
        self.member.delete()
        self.assertEqual(Review.objects.count(), 2)

    def test_actor_management_is_admin_only_and_cannot_change_cast(self):
        actor = Actor.objects.create(name="Protected actor", bio="Biography", avatar="actors/test.jpg")
        self.movie.cast.add(actor)
        operations = [("actor_add", []), ("actor_edit", [actor.pk]), ("actor_delete", [actor.pk])]
        for signed_in in (False, True):
            if signed_in:
                self.client.force_login(self.member)
            for name, args in operations:
                for method in (self.client.get, self.client.post):
                    response = method(reverse(name, args=args))
                    self.assertEqual(response.status_code, 403 if signed_in else 302)
            self.assertNotContains(self.client.get(reverse("actor_list")), reverse("actor_add"))
            detail = self.client.get(reverse("actor_detail", args=[actor.pk]))
            self.assertNotContains(detail, reverse("actor_edit", args=[actor.pk]))
            self.assertNotContains(detail, reverse("actor_delete", args=[actor.pk]))
        actor.refresh_from_db()
        self.assertEqual(actor.name, "Protected actor")
        self.assertTrue(self.movie.cast.filter(pk=actor.pk).exists())
        self.assertEqual(Actor.objects.count(), 1)

    def test_admin_can_create_update_and_delete_actors(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("actor_add"), {
            "name": "Admin actor", "bio": "Biography", "avatar": upload(),
        })
        self.assertEqual(response.status_code, 302)
        actor = Actor.objects.get(name="Admin actor")
        self.assertContains(self.client.get(reverse("actor_list")), reverse("actor_add"))
        response = self.client.post(reverse("actor_edit", args=[actor.pk]), {
            "name": "Updated actor", "bio": "Updated biography",
        })
        self.assertEqual(response.status_code, 302)
        actor.refresh_from_db()
        self.assertEqual(actor.name, "Updated actor")
        self.assertEqual(self.client.post(reverse("actor_delete", args=[actor.pk])).status_code, 302)
        self.assertFalse(Actor.objects.filter(pk=actor.pk).exists())

    def test_auth_pages_and_guest_prompt_support_arabic(self):
        self.client.cookies["django_language"] = "ar"
        for name in ("login", "register"):
            response = self.client.get(reverse(name))
            self.assertContains(response, '<html lang="ar" dir="rtl">')
            self.assertContains(response, "إنشاء حساب" if name == "register" else "تسجيل الدخول")
        self.assertContains(self.client.get(self.detail), "سجّل دخولك أو أنشئ حسابًا")
