from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from movies.models import Movie, Review


class MovieLabTests(TestCase):
    def setUp(self):
        for i in range(15):
            Movie.objects.create(
                title=f"Movie {i:02}", description="A sample movie for the lab test.",
                release_year=2000 + i,
                category=[Movie.Category.HORROR, Movie.Category.ACTION, Movie.Category.DRAMA][i % 3],
                age_rating=Movie.AgeRating.PG, featured_image="movies/featured/example.jpg",
            )

    def test_six_movies_per_page_and_next(self):
        url = reverse("movies:all")
        first = self.client.get(url)
        second = self.client.get(url + "?page=2")
        third = self.client.get(url + "?page=3")
        self.assertEqual(len(first.context["movies"]), 6)
        self.assertEqual(len(second.context["movies"]), 6)
        self.assertEqual(len(third.context["movies"]), 3)
        self.assertEqual(first.context["total_results"], 15)

    def test_multiple_categories_or_filter_and_pagination(self):
        response = self.client.get(reverse("movies:all"), {
            "category": ["horror", "action"], "page": "2",
        })
        self.assertEqual(response.context["total_results"], 10)
        self.assertEqual(len(response.context["movies"]), 4)
        self.assertIn("category=horror", response.context["query_string"])
        self.assertIn("category=action", response.context["query_string"])
        self.assertTrue(all(m.category in ("horror", "action") for m in response.context["movies"]))

    def test_average_from_reviews_on_detail_and_cards(self):
        movie = Movie.objects.first()
        Review.objects.create(movie=movie, text="Great movie indeed", score=4)
        Review.objects.create(movie=movie, text="Good performance", score=2)
        detail = self.client.get(reverse("movies:detail", args=[movie.pk]))
        self.assertEqual(detail.context["movie"].avg_score, 3)
        self.assertEqual(detail.context["movie"].review_count, 2)
        listing = self.client.get(reverse("movies:all"), {"q": movie.title})
        self.assertEqual(listing.context["movies"][0].avg_score, 3)
        self.assertContains(listing, "3.0")

    def test_success_message_after_review(self):
        movie = Movie.objects.first()
        user = get_user_model().objects.create_user("reviewer_lab", password="strong-test-pass-123")
        self.client.force_login(user)
        response = self.client.post(reverse("movies:detail", args=[movie.pk]), {
            "score": 5, "text": "An excellent movie to watch!",
        }, follow=True)
        self.assertEqual(movie.reviews.count(), 1)
        self.assertContains(response, "Your review was posted")

    def test_invalid_review_has_error_message(self):
        movie = Movie.objects.first()
        user = get_user_model().objects.create_user("reviewer_invalid", password="strong-test-pass-123")
        self.client.force_login(user)
        response = self.client.post(reverse("movies:detail", args=[movie.pk]), {
            "score": 5, "text": "short",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(movie.reviews.count(), 0)
        self.assertContains(response, "Review not saved")

    def test_annotated_average_highest_and_review_statistics(self):
        movie = Movie.objects.first()
        Review.objects.create(movie=movie, text="Very nice film", score=2)
        Review.objects.create(movie=movie, text="Amazing movie", score=5)
        Review.objects.create(movie=movie, text="Solid movie", score=5)
        detail = self.client.get(reverse("movies:detail", args=[movie.pk]))
        item = detail.context["movie"]
        self.assertAlmostEqual(item.avg_score, 4.0)
        self.assertEqual(item.highest_score, 5)
        self.assertEqual(item.review_count, 3)
        self.assertContains(detail, "Highest review score")
        self.assertContains(detail, "Movie average: 4.0/5")
        self.assertEqual(detail.context["reviews"].count(), 3)

    def test_unreviewed_movie_has_no_artificial_average_or_highest(self):
        movie = Movie.objects.first()
        obj = self.client.get(reverse("movies:detail", args=[movie.pk])).context["movie"]
        self.assertIsNone(obj.avg_score)
        self.assertIsNone(obj.highest_score)
        self.assertEqual(obj.review_count, 0)

    def test_home_aggregate_stats_and_review_annotations(self):
        movie = Movie.objects.first()
        Review.objects.create(movie=movie, text="Average movie", score=1)
        Review.objects.create(movie=movie, text="Excellent work", score=5)
        home = self.client.get(reverse("main:home"))
        self.assertEqual(home.context["rating_stats"]["average"], 3)
        self.assertEqual(home.context["rating_stats"]["highest"], 5)
        latest = home.context["latest_reviews"][0]
        self.assertEqual(latest.movie_avg_score, 3)
        self.assertEqual(latest.movie_highest_score, 5)
        self.assertEqual(latest.movie_review_count, 2)
