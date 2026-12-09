from django.urls import reverse

from core.testutils import MediaTestCase

from .models import Review


class ReviewTests(MediaTestCase):
    def setUp(self):
        self.movie = self.make_movie()
        self.other = self.make_movie("Shadow City")
        self.url = reverse("reviews:add_review", args=[self.movie.pk])

    def test_only_scores_1_to_5(self):                                        # check 14
        self.login_member()
        for bad in (0, 6, -1, "abc", ""):
            res = self.client.post(self.url, {"score": bad, "text": "Nice movie"})
            self.assertEqual(res.status_code, 400, bad)
        self.assertEqual(Review.objects.count(), 0)
        for good in (1, 5):
            self.client.post(self.url, {"score": good, "text": "Nice movie"})
        self.assertEqual(Review.objects.count(), 2)

    def test_review_appears_on_the_right_movie(self):                         # check 15
        self.login_member()
        res = self.client.post(self.url, {"score": 4, "text": "Loved the visuals"})
        self.assertRedirects(res, f"{self.movie.get_absolute_url()}#reviews")
        self.assertContains(self.client.get(self.movie.get_absolute_url()), "Loved the visuals")
        self.assertNotContains(self.client.get(self.other.get_absolute_url()), "Loved the visuals")

    def test_average_score_is_calculated(self):
        for score in (5, 4, 3):
            Review.objects.create(movie=self.movie, score=score, text="ok")
        res = self.client.get(self.movie.get_absolute_url())
        self.assertEqual(res.context["rating"], {"average": 4.0, "count": 3})
        self.assertContains(res, "4.0")
        list_movie = [m for m in self.client.get(reverse("movies:movie_list")).context["movies"] if m.pk == self.movie.pk][0]
        self.assertEqual((list_movie.avg_score, list_movie.review_count), (4.0, 3))

    def test_get_is_not_allowed_and_errors_are_shown(self):
        self.login_member()
        self.assertEqual(self.client.get(self.url).status_code, 405)
        res = self.client.post(self.url, {"score": "", "text": ""})
        self.assertContains(res, "Choose a score from 1 to 5.", status_code=400)
        self.assertContains(res, "Write a few words about the movie.", status_code=400)

    def test_review_needs_csrf(self):
        from django.test import Client
        strict = Client(enforce_csrf_checks=True)
        self.assertEqual(strict.post(self.url, {"score": 5, "text": "Nice"}).status_code, 403)
