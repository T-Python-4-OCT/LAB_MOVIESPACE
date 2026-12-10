"""Regression checks for pagination, OR-category filtering and visitor ratings."""

from django.contrib.auth import get_user_model
from decimal import Decimal
from tempfile import TemporaryDirectory

from django.contrib import messages
from django.test import TestCase, override_settings
from django.urls import reverse

from actors.models import Actor
from movies.models import Bookmark, Movie, Review
from movies.tests import upload


class LabUpdatesTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_user(username="test_admin", is_staff=True)
        self.client.force_login(self.admin)
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        storage = override_settings(MEDIA_ROOT=directory.name)
        storage.enable()
        self.addCleanup(storage.disable)

    def film(self, title="Sample film", **fields):
        values = dict(description="A story.", release_year=2025, category="Drama",
                      age_rating="PG", featured_image="movies/test.jpg")
        values.update(fields)
        return Movie.objects.create(title=title, **values)

    def test_actors_show_ten_per_page_and_keep_search(self):
        Actor.objects.bulk_create([
            Actor(name=f"Performer {index:02}", bio="A performer.", avatar="actors/test.jpg")
            for index in range(23)
        ])
        pages = [self.client.get(reverse("actor_list"), {"q": "Performer", "page": number})
                 for number in (1, 2, 3)]
        self.assertEqual([len(response.context["actors"]) for response in pages], [10, 10, 3])
        identifiers = [actor.pk for response in pages for actor in response.context["actors"]]
        self.assertEqual(len(set(identifiers)), 23)
        self.assertContains(pages[0], "q=Performer&amp;page=2")
        self.assertContains(pages[1], "q=Performer&amp;page=1")
        self.assertEqual(pages[0].context["page_obj"].paginator.count, 23)
        self.assertEqual(self.client.get(reverse("actor_list"), {"page": "bad"}).context["page_obj"].number, 1)
        self.assertEqual(self.client.get(reverse("actor_list"), {"page": 9999}).context["page_obj"].number, 3)
        empty = self.client.get(reverse("actor_list"), {"q": "No such person", "page": 99})
        self.assertContains(empty, "No actors found")
        self.assertEqual(empty.context["page_obj"].paginator.count, 0)

    def test_categories_are_or_combined_and_preserved_across_pages(self):
        for index in range(24):
            self.film(f"Chosen {index:02}", category=["Horror", "Action", "Drama"][index % 3],
                      age_rating="16+" if index == 9 else "PG")
        self.film("Unrelated title", category="Horror")
        query = {"q": "Chosen", "category": ["Horror", "Action"], "age_rating": "PG", "sort": "title"}
        first = self.client.get(reverse("movie_list"), query)
        second = self.client.get(reverse("movie_list"), {**query, "page": 2})
        self.assertEqual([len(response.context["movies"]) for response in (first, second)], [10, 5])
        expected = set(Movie.objects.filter(title__contains="Chosen", category__in=["Horror", "Action"], age_rating="PG"))
        shown = [movie for response in (first, second) for movie in response.context["movies"]]
        self.assertEqual(set(shown), expected)
        self.assertEqual(len(shown), len(set(shown)))
        self.assertContains(first, "category=Horror&amp;category=Action")
        for response in (first, second):
            self.assertEqual(response.context["selected_categories"], ["Horror", "Action"])
            for category in ("Horror", "Action"):
                self.assertContains(response, f'<input type="checkbox" name="category" value="{category}" checked>', html=True)
        reset = self.client.get(reverse("movie_list"))
        self.assertEqual(reset.context["selected_categories"], [])
        self.assertEqual(reset.context["page_obj"].paginator.count, 25)
        self.assertEqual(len(reset.context["movies"]), 10)
        empty = self.client.get(reverse("movie_list"), {**query, "q": "No matches", "page": 99})
        self.assertContains(empty, "No movies found")

    def test_review_average_is_visible_on_details_and_every_card_location(self):
        movie = self.film(imdb_rating=Decimal("8.9"))
        Bookmark.objects.create(user=self.admin, movie=movie)
        other = self.film("Another drama")
        actor = Actor.objects.create(name="A performer", bio="A biography.", avatar="actors/test.jpg")
        movie.cast.add(actor)
        Review.objects.create(movie=movie, score=2, text="First opinion")
        review = Review.objects.create(movie=movie, score=5, text="Second opinion")
        detail = self.client.get(reverse("movie_detail", args=[movie.pk]))
        self.assertEqual(detail.context["movie"].average_score, 3.5)
        self.assertContains(detail, "<strong>3.5</strong>", html=True)
        paths = [reverse("home"), reverse("movie_list"), reverse("watchlist"),
                 reverse("search") + "?q=Sample", reverse("actor_detail", args=[actor.pk]),
                 reverse("movie_detail", args=[other.pk])]
        for path in paths:
            with self.subTest(path=path):
                self.assertContains(self.client.get(path), "<bdi>3.5/5</bdi>", html=True)
        Review.objects.create(movie=movie, score=4, text="Third opinion")
        self.assertContains(self.client.get(reverse("movie_list")), "<bdi>3.7/5</bdi>", html=True)
        review.delete()
        self.assertContains(self.client.get(reverse("movie_list")), "<bdi>3.0/5</bdi>", html=True)
        Review.objects.filter(movie=movie).delete()
        self.assertContains(self.client.get(reverse("movie_detail", args=[movie.pk])), "No ratings yet")
        self.assertContains(self.client.get(reverse("movie_list")), "No ratings yet")

    def assert_success(self, response, expected):
        self.assertEqual(response.status_code, 200)
        feedback = list(response.context["messages"])
        self.assertTrue(any(message.level == messages.SUCCESS and str(message) == expected for message in feedback))
        self.assertContains(response, expected)

    def test_feedback_for_creating_updating_deleting_reviews_and_images(self):
        response = self.client.post(reverse("actor_add"), {
            "name": "New performer", "bio": "Biography", "avatar": upload(),
        }, follow=True)
        self.assert_success(response, "Actor added successfully.")
        actor = Actor.objects.get(name="New performer")
        response = self.client.post(reverse("actor_edit", args=[actor.pk]), {
            "name": "Edited performer", "bio": "Updated biography",
        }, follow=True)
        self.assert_success(response, "Actor updated successfully.")
        data = dict(title="New film", description="A story", release_year=2025,
                    category="Drama", age_rating="PG", cast=[actor.pk])
        response = self.client.post(reverse("movie_add"), {**data, "featured_image": upload()}, follow=True)
        self.assert_success(response, "Movie added successfully.")
        movie = Movie.objects.get(title="New film")
        response = self.client.post(reverse("movie_edit", args=[movie.pk]), {**data, "title": "Edited film"}, follow=True)
        self.assert_success(response, "Movie updated successfully.")
        response = self.client.post(reverse("gallery_add", args=[movie.pk]), {"image": upload()}, follow=True)
        self.assert_success(response, "Gallery image added. You can add another below.")
        picture = movie.gallery.get()
        response = self.client.post(reverse("gallery_delete", args=[movie.pk, picture.pk]), follow=True)
        self.assert_success(response, "Gallery image removed.")
        response = self.client.post(reverse("movie_detail", args=[movie.pk]), {"score": 4, "text": "My review"}, follow=True)
        self.assert_success(response, "Your review is now part of the conversation.")
        self.assertEqual(response.context["movie"].average_score, 4)
        self.assert_success(self.client.post(reverse("movie_delete", args=[movie.pk]), follow=True), "Movie deleted.")
        self.assert_success(self.client.post(reverse("actor_delete", args=[actor.pk]), follow=True), "Actor deleted.")

    def test_invalid_submission_does_not_claim_success(self):
        response = self.client.post(reverse("movie_add"), {"title": ""})
        self.assertTrue(response.context["form"].errors)
        self.assertFalse(list(response.context["messages"]))
        self.assertEqual(Movie.objects.count(), 0)
