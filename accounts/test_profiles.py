"""LAB — User profiles: every user has a profile page showing their ratings, reviews and usual profile details."""
from django.contrib.auth.models import User
from django.urls import reverse

from accounts.models import Profile
from core.testutils import MediaTestCase, image_file
from reviews.models import Review


class ProfileTests(MediaTestCase):
    def setUp(self):
        self.sara = self.make_member("sara")
        self.a = self.make_movie("Alpha Night", year=2001)
        self.b = self.make_movie("Beta Dawn", year=2010, category="horror")
        self.c = self.make_movie("Gamma Road", year=2020, category="horror")
        for movie, score in ((self.a, 5), (self.b, 4), (self.c, 2)):
            Review.objects.create(movie=movie, user=self.sara, score=score, text=f"Sara on {movie.title}")
        self.url = reverse("accounts:profile", args=["sara"])

    def test_every_user_gets_a_profile(self):
        user = User.objects.create_user("new", password="Strong-pass-2026")
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.client.post(reverse("accounts:signup"), {"username": "via_form", "password1": "Strong-pass-2026",
                                                       "password2": "Strong-pass-2026"})
        self.assertTrue(Profile.objects.filter(user__username="via_form").exists())

    def test_profile_shows_ratings_stats_and_details(self):
        res = self.client.get(self.url)
        self.assertEqual(res.status_code, 200)
        stats = res.context["stats"]
        self.assertEqual((stats["total"], stats["movies"]), (3, 3))
        self.assertAlmostEqual(stats["average"], 11 / 3)
        self.assertContains(res, "3.7")
        self.assertEqual(res.context["top_genre"], "Horror")
        self.assertEqual([r.movie.title for r in res.context["top_rated"]], ["Alpha Night", "Beta Dawn"])  # 4+ only
        bars = {row["score"]: row for row in res.context["distribution"]}
        self.assertEqual((bars[5]["count"], bars[4]["count"], bars[2]["count"], bars[3]["count"]), (1, 1, 1, 0))
        self.assertEqual(bars[5]["percent"], 33)
        for text in ("Sara on Gamma Road", "Member since", "@sara", "Rating breakdown"):
            self.assertContains(res, text)
        titles = [r.movie.title for r in res.context["reviews"]]
        self.assertEqual(titles, ["Gamma Road", "Beta Dawn", "Alpha Night"])  # newest first

    def test_breakdown_counts_repeated_scores(self):
        for movie in (self.b, self.c):
            Review.objects.create(movie=movie, user=self.sara, score=5, text="again")
        bars = {row["score"]: row["count"] for row in self.client.get(self.url).context["distribution"]}
        self.assertEqual(bars, {5: 3, 4: 1, 3: 0, 2: 1, 1: 0})

    def test_reviews_on_the_profile_are_paginated(self):
        for i in range(5):
            Review.objects.create(movie=self.a, user=self.sara, score=3, text=f"extra {i}")
        page1 = self.client.get(self.url)
        self.assertEqual(len(page1.context["reviews"]), 6)
        page2 = self.client.get(self.url, {"page": 2})
        self.assertEqual(len(page2.context["reviews"]), 2)

    def test_only_the_owner_sees_private_details_and_edit_buttons(self):
        self.sara.email = "sara@example.com"
        self.sara.save()
        visitor = self.client.get(self.url)
        self.assertNotContains(visitor, "sara@example.com")
        self.assertNotContains(visitor, reverse("accounts:profile_edit"))
        self.client.force_login(self.sara)
        own = self.client.get(self.url)
        self.assertContains(own, "sara@example.com")
        self.assertContains(own, reverse("accounts:profile_edit"))
        self.assertContains(own, "Change password")

    def test_my_profile_and_unknown_users(self):
        self.assertEqual(self.client.get(reverse("accounts:my_profile")).status_code, 302)  # login first
        self.client.force_login(self.sara)
        self.assertRedirects(self.client.get(reverse("accounts:my_profile")), self.url)
        self.assertEqual(self.client.get(reverse("accounts:profile", args=["nobody"])).status_code, 404)

    def test_edit_own_profile_with_photo(self):
        self.assertTrue(self.client.get(reverse("accounts:profile_edit"))["Location"].startswith(reverse("accounts:login")))
        self.client.force_login(self.sara)
        res = self.client.post(reverse("accounts:profile_edit"), {
            "first_name": "Sara", "last_name": "Alqahtani", "email": "sara@example.com", "location": "Riyadh",
            "favorite_category": "drama", "bio": "Horror fan.", "avatar": image_file("me.png")})
        self.assertRedirects(res, self.url)
        self.sara.refresh_from_db()
        profile = self.sara.profile
        self.assertEqual((self.sara.get_full_name(), profile.location, profile.favorite_category, profile.bio),
                         ("Sara Alqahtani", "Riyadh", "drama", "Horror fan."))
        self.assertTrue(profile.avatar.name.startswith("profiles/"))
        page = self.client.get(self.url)
        self.assertContains(page, "Sara Alqahtani")
        self.assertContains(page, "Riyadh")
        self.client.post(reverse("accounts:profile_edit"), {"first_name": "Sara", "last_name": "Alqahtani",
                                                             "email": "sara@example.com", "remove_avatar": "on"})
        profile.refresh_from_db()
        self.assertFalse(profile.avatar)

    def test_edit_validation(self):
        User.objects.create_user("other", email="taken@example.com", password="Strong-pass-2026")
        self.client.force_login(self.sara)
        res = self.client.post(reverse("accounts:profile_edit"), {"email": "TAKEN@example.com", "bio": "x" * 501})
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Another account already uses this email.")
        self.assertTrue(res.context["profile_form"].errors["bio"])

    def test_change_password_keeps_you_signed_in(self):
        self.client.force_login(self.sara)
        res = self.client.post(reverse("accounts:password_change"), {
            "old_password": "Member-pass-123", "new_password1": "New-strong-pass-2026",
            "new_password2": "New-strong-pass-2026"})
        self.assertRedirects(res, self.url)
        self.assertIn("_auth_user_id", self.client.session)
        self.sara.refresh_from_db()
        self.assertTrue(self.sara.check_password("New-strong-pass-2026"))

    def test_review_authors_link_to_their_profiles(self):
        detail = self.client.get(self.a.get_absolute_url())
        self.assertContains(detail, f'href="{self.url}"')
        home = self.client.get(reverse("core:home"))
        self.assertContains(home, f'href="{self.url}"')
        self.client.force_login(self.sara)
        self.assertContains(self.client.get(reverse("core:home")), reverse("accounts:my_profile"))

    def test_empty_profile(self):
        self.make_member("quiet")
        res = self.client.get(reverse("accounts:profile", args=["quiet"]))
        self.assertContains(res, "hasn't reviewed any movie yet")
        self.assertIsNone(res.context["stats"]["average"])
