import io

from django.core.management import call_command
from django.urls import reverse

from actors.models import Actor, Director
from movies.models import Movie, MovieImage
from reviews.models import Review

from .testutils import MediaTestCase


class HomePageTests(MediaTestCase):
    def test_home_loads_when_empty(self):                                     # check 1
        res = self.client.get(reverse("core:home"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "No movies yet")

    def test_home_sections_use_real_data(self):
        ryan, lily = self.make_actor("Ryan Cole"), self.make_actor("Lily Monroe")
        good = self.make_movie("Beyond the Light", cast=[ryan, lily])
        other = self.make_movie("Shadow City", cast=[ryan])
        Review.objects.create(movie=good, score=5, text="Wonderful")
        Review.objects.create(movie=other, score=2, text="Not for me")
        res = self.client.get(reverse("core:home"))
        self.assertEqual(res.context["featured"][0], good)                    # featured = best rated
        self.assertEqual([m.title for m in res.context["top_movies"]], ["Beyond the Light", "Shadow City"])
        self.assertEqual([a.name for a in res.context["top_actors"]], ["Ryan Cole", "Lily Monroe"])  # by movies
        self.assertEqual(res.context["top_actors"][0].movie_count, 2)
        self.assertContains(res, good.get_absolute_url())                     # cards link to details
        self.assertContains(res, reverse("actors:actor_detail", args=[ryan.pk]))

    def test_latest_reviews_newest_first_and_updated(self):                   # check 16
        self.login_member()
        movie = self.make_movie()
        Review.objects.create(movie=movie, score=4, text="First review")
        self.client.post(reverse("reviews:add_review", args=[movie.pk]), {"score": 5, "text": "Newest review"})
        latest = self.client.get(reverse("core:home")).context["latest_reviews"]
        self.assertEqual([r.text for r in latest], ["Newest review", "First review"])

    def test_navigation_and_footer_on_every_page(self):                       # check 21
        self.login_admin()
        actor = self.make_actor()
        movie = self.make_movie(cast=[actor])
        urls = [reverse("core:home"), reverse("movies:movie_list"), movie.get_absolute_url(),
                reverse("movies:movie_create"), reverse("movies:movie_edit", args=[movie.pk]),
                reverse("movies:movie_delete", args=[movie.pk]), reverse("actors:actor_list"),
                actor.get_absolute_url(), reverse("actors:actor_create"),
                reverse("actors:actor_edit", args=[actor.pk]), reverse("actors:actor_delete", args=[actor.pk])]
        for url in urls:                                                       # all 11 pages
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, url)
            self.assertContains(res, 'class="site-header"')
            self.assertContains(res, 'class="site-footer"')
            for link in (reverse("core:home"), reverse("movies:movie_list"), reverse("actors:actor_list")):
                self.assertContains(res, f'href="{link}"')

    def test_404_page(self):
        res = self.client.get("/movies/999/")
        self.assertEqual(res.status_code, 404)


class SeedCommandTests(MediaTestCase):
    def test_seed_is_repeatable(self):
        call_command("seed_hhmdb", stdout=io.StringIO())
        call_command("seed_hhmdb", stdout=io.StringIO())   # no duplicates
        self.assertEqual(Movie.objects.count(), 14)
        self.assertEqual(Actor.objects.count(), 67)
        self.assertEqual(Director.objects.count(), 12)
        self.assertEqual(MovieImage.objects.count(), 14 * 8)  # 8 gallery images per movie
        self.assertEqual(Review.objects.count(), 28)
        self.assertEqual(Movie.objects.get(title="Inception").cast.count(), 5)
        self.assertEqual(Actor.objects.get(name="Leonardo DiCaprio").movies.count(), 2)
        self.assertEqual(Director.objects.get(name="Christopher Nolan").movies.count(), 3)
        self.assertFalse(Actor.objects.get(name="Tom Hanks").avatar)  # real people have no photo
        self.assertEqual(set(Movie.objects.values_list("category", flat=True)), set(Movie.Category.values))
        self.assertLessEqual(set(Movie.objects.values_list("age_rating", flat=True)), set(Movie.AgeRating.values))


class ImportMovieImagesTests(MediaTestCase):
    def test_import_replaces_poster_and_gallery(self):
        import tempfile
        from pathlib import Path
        from PIL import Image
        call_command("seed_hhmdb", stdout=io.StringIO())
        root = Path(tempfile.mkdtemp())
        movie_dir = root / "Mad Max - Fury Road (2015)"
        (movie_dir / "Gallery").mkdir(parents=True)
        Image.new("RGB", (60, 90)).save(movie_dir / "Poster_Official.jpg")
        for n in range(3):
            Image.new("RGB", (160, 90)).save(movie_dir / "Gallery" / f"still_{n}.jpg")
        (movie_dir / "People").mkdir()
        Image.new("RGB", (300, 400)).save(movie_dir / "People" / "Director_01_george_miller_filmmaker.jpg")
        Image.new("RGB", (300, 400)).save(movie_dir / "People" / "Actor_05_zo_kravitz.jpg")
        Image.new("RGB", (300, 400)).save(movie_dir / "People" / "Actor_09_nobody_here.jpg")
        (root / "Actors").mkdir()
        Image.new("RGB", (500, 300)).save(root / "Actors" / "Tom Hanks.jpg")
        (root / "Unknown Film (1990)").mkdir()

        out = io.StringIO()
        call_command("import_movie_images", str(root), stdout=out)
        movie = Movie.objects.get(title="Mad Max: Fury Road")
        self.assertIn("mad-max-fury-road-poster", movie.featured_image.name)
        self.assertEqual(movie.images.count(), 3)
        self.assertIn("Skipped 'Unknown Film (1990)'", out.getvalue())
        self.assertIn("not matched: Actor_09_nobody_here.jpg", out.getvalue())
        self.assertTrue(Director.objects.get(name="George Miller").avatar)
        kravitz = Actor.objects.get(name="Zoë Kravitz")
        self.assertEqual((kravitz.avatar.width, kravitz.avatar.height), (600, 600))  # cropped to a square
        self.assertTrue(Actor.objects.get(name="Tom Hanks").avatar)

        call_command("seed_hhmdb", stdout=io.StringIO())   # seed leaves the imported gallery alone
        self.assertEqual(movie.images.count(), 3)
        self.assertIn("mad-max-fury-road-poster", Movie.objects.get(pk=movie.pk).featured_image.name)


class SearchAndWatchlistTests(MediaTestCase):
    def setUp(self):
        self.hanks = self.make_actor("Tom Hanks")
        self.director = self.make_director("Robert Zemeckis")
        self.movie = self.make_movie("Forrest Gump", year=1994, cast=[self.hanks])
        self.movie.director = self.director
        self.movie.save()
        self.make_movie("Cast Away", year=2000)

    def test_search_page_finds_titles_and_people(self):
        res = self.client.get(reverse("core:search"), {"q": "hanks"})
        self.assertEqual(list(res.context["movies"]), [self.movie])        # found through its cast
        self.assertEqual(list(res.context["actors"]), [self.hanks])
        res = self.client.get(reverse("core:search"), {"q": "gump", "type": "people"})
        self.assertEqual(res.context["movies"], [])
        self.assertEqual(self.client.get(reverse("core:search")).context["total"], 0)

    def test_suggestions_are_json(self):
        data = self.client.get(reverse("core:search_suggest"), {"q": "forr"}).json()
        self.assertEqual([m["title"] for m in data["movies"]], ["Forrest Gump"])
        self.assertEqual(data["movies"][0]["url"], self.movie.get_absolute_url())
        self.assertEqual(data["movies"][0]["extra"], "Tom Hanks")
        people = self.client.get(reverse("core:search_suggest"), {"q": "zem"}).json()["people"]
        self.assertEqual(people[0]["name"], "Robert Zemeckis")
        self.assertIn("Director", people[0]["extra"])
        self.assertEqual(self.client.get(reverse("core:search_suggest")).json(), {"movies": [], "people": []})

    def test_watchlist_page_and_buttons(self):
        self.assertContains(self.client.get(reverse("core:watchlist")), "Your Watchlist")
        res = self.client.get(reverse("movies:movie_list"))
        self.assertContains(res, f'data-watch="{self.movie.pk}"')           # every poster can be saved

    def test_initials_filter(self):
        from core.templatetags.hhmdb import initials
        self.assertEqual(initials("Tom Hanks"), "TH")
        self.assertEqual(initials("Lana & Lilly Wachowski"), "LW")
        self.assertEqual(initials("Zendaya"), "Z")
