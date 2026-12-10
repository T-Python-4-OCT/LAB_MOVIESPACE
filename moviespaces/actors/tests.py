from django.test import TestCase
from django.urls import reverse

from actors.models import Actor


class ActorPaginationTests(TestCase):
    def setUp(self):
        for i in range(14):
            Actor.objects.create(name=f"Actor {i:02}", bio="A biography of this movie actor.", avatar="actors/avatars/test.jpg")

    def test_six_actors_per_page(self):
        url = reverse("actors:all")
        self.assertEqual(len(self.client.get(url).context["actors"]), 6)
        self.assertEqual(len(self.client.get(url + "?page=2").context["actors"]), 6)
        self.assertEqual(len(self.client.get(url + "?page=3").context["actors"]), 2)

    def test_search_is_preserved_in_pagination(self):
        response = self.client.get(reverse("actors:all"), {"q": "Actor", "page": 2})
        self.assertEqual(response.context["total_results"], 14)
        self.assertEqual(response.context["query_string"], "q=Actor")
        self.assertContains(response, "page=3")

    def test_actor_annotations_do_not_multiply_movies_with_multiple_reviews(self):
        from movies.models import Movie, Review
        actor = Actor.objects.first()
        first = Movie.objects.create(title="Film 1", description="x", release_year=2018,
                                     category=Movie.Category.DRAMA, age_rating=Movie.AgeRating.PG,
                                     featured_image="movies/featured/example.jpg")
        second = Movie.objects.create(title="Film 2", description="x", release_year=2019,
                                      category=Movie.Category.ACTION, age_rating=Movie.AgeRating.PG,
                                      featured_image="movies/featured/example.jpg")
        first.cast.add(actor)
        second.cast.add(actor)
        Review.objects.create(movie=first, text="One test review", score=1)
        Review.objects.create(movie=first, text="Two test review", score=5)
        Review.objects.create(movie=second, text="Three test review", score=3)
        detail = self.client.get(reverse("actors:detail", args=[actor.pk]))
        annotated = detail.context["actor"]
        self.assertEqual(annotated.movie_count, 2)
        self.assertEqual(annotated.review_count, 3)
        self.assertEqual(annotated.avg_score, 3)
        self.assertEqual(annotated.highest_score, 5)
