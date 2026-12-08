import shutil
import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from actors.models import Actor

from .models import Movie, MovieImage, Review

TEMP_MEDIA = tempfile.mkdtemp()


def make_image(name="test.png"):
    buffer = BytesIO()
    Image.new("RGB", (20, 20), "red").save(buffer, "PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class MovieSpaceTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.lina = Actor.objects.create(name="Lina Haddad", bio="Bio")
        self.omar = Actor.objects.create(name="Omar Saleh", bio="Bio")
        self.night = Movie.objects.create(title="The Night Watchers", description="d", release_year=2024,
                                          category="horror", age_rating="16+")
        self.diner = Movie.objects.create(title="Night Shift Diner", description="d", release_year=2023,
                                          category="comedy", age_rating="PG-13")
        self.dark = Movie.objects.create(title="Whispers in the Dark", description="d", release_year=2019,
                                         category="horror", age_rating="18+")
        self.night.cast.add(self.lina, self.omar)
        self.dark.cast.add(self.lina)

    def test_search_and_filters(self):
        url = reverse("movies:all_movies_view")
        res = self.client.get(url, {"search": "NIGHT"})
        self.assertEqual(set(res.context["movies"]), {self.night, self.diner})
        res = self.client.get(url, {"search": "night", "category": "horror", "age_rating": "16+"})
        self.assertEqual(list(res.context["movies"]), [self.night])
        self.assertContains(res, 'value="night"')
        self.assertContains(res, 'value="horror" checked')
        res = self.client.get(url, {"category": "horror"})
        self.assertEqual(set(res.context["movies"]), {self.night, self.dark})
        res = self.client.get(url, {"search": "zzz"})
        self.assertContains(res, "No movies match")
        self.assertEqual(len(self.client.get(url).context["movies"]), 3)

    def test_multi_category_filter(self):
        url = reverse("movies:all_movies_view")
        # Horror OR Comedy -> all three movies
        res = self.client.get(url, {"category": ["horror", "comedy"]})
        self.assertEqual(set(res.context["movies"]), {self.night, self.diner, self.dark})
        self.assertContains(res, 'value="horror" checked')
        self.assertContains(res, 'value="comedy" checked')
        self.assertNotContains(res, 'value="drama" checked')
        # combined with the title search and the age rating
        res = self.client.get(url, {"category": ["horror", "comedy"], "search": "night", "age_rating": "PG-13"})
        self.assertEqual(list(res.context["movies"]), [self.diner])
        # unknown values are ignored
        res = self.client.get(url, {"category": ["nope"]})
        self.assertEqual(len(res.context["movies"]), 3)
        # page links keep every selected category
        for i in range(10):
            Movie.objects.create(title=f"Scary {i}", description="d", release_year=2001, category="horror", age_rating="R")
        res = self.client.get(url, {"category": ["horror", "comedy"], "search": ""})
        self.assertContains(res, "category=horror&amp;category=comedy&amp;search=&page=2")

    def test_actor_pagination_keeps_search(self):
        for i in range(8):
            Actor.objects.create(name=f"Sam Extra {i}", bio="b")
        url = reverse("actors:all_actors_view")
        res = self.client.get(url, {"search": "sam"})
        self.assertEqual(res.context["total"], 8)
        self.assertEqual(len(res.context["actors"]), 6)
        self.assertContains(res, "Page 1 of 2")
        self.assertContains(res, "?search=sam&page=2")
        res = self.client.get(url, {"search": "sam", "page": 2})
        self.assertEqual(len(res.context["actors"]), 2)

    def test_average_rating_display(self):
        detail = reverse("movies:movie_detail_view", args=[self.night.id])
        res = self.client.get(detail)
        self.assertIsNone(res.context["avg_score"])
        self.assertContains(res, "No reviews yet")
        Review.objects.create(movie=self.night, text="a", score=4)
        Review.objects.create(movie=self.night, text="b", score=3)
        Review.objects.create(movie=self.night, text="c", score=4)
        res = self.client.get(detail)
        self.assertContains(res, "<strong>3.7</strong>")
        # cards on the All Movies page show the average too
        res = self.client.get(reverse("movies:all_movies_view"), {"search": "watchers"})
        self.assertEqual(round(res.context["movies"][0].avg_score, 1), 3.7)
        self.assertContains(res, "<strong>3.7</strong>")

    def test_messages_feedback(self):
        res = self.client.post(reverse("movies:add_movie_view"), {
            "title": "Msg Movie", "description": "x", "release_year": 2020, "category": "action", "age_rating": "PG",
        }, follow=True)
        self.assertContains(res, "alert-success")
        self.assertContains(res, "“Msg Movie” was added.")
        movie = Movie.objects.get(title="Msg Movie")

        res = self.client.post(reverse("movies:movie_detail_view", args=[movie.id]), {"score": 5, "text": "Great"}, follow=True)
        self.assertContains(res, "Your review of “Msg Movie” was posted.")
        res = self.client.post(reverse("movies:movie_detail_view", args=[movie.id]), {"text": ""})
        self.assertContains(res, "alert-danger")  # messages.error -> "danger" via MESSAGE_TAGS

        res = self.client.post(reverse("movies:add_gallery_image_view", args=[movie.id]), {"image": make_image()}, follow=True)
        self.assertContains(res, "The image was added to the gallery.")
        image = movie.gallery.first()
        res = self.client.post(reverse("movies:delete_gallery_image_view", args=[movie.id, image.id]), follow=True)
        self.assertContains(res, "The image was removed from the gallery.")

        res = self.client.post(reverse("movies:delete_movie_view", args=[movie.id]), follow=True)
        self.assertContains(res, "“Msg Movie” was deleted.")

        res = self.client.post(reverse("actors:add_actor_view"), {"name": "Msg Actor", "bio": "b"}, follow=True)
        self.assertContains(res, "“Msg Actor” was added.")
        actor = Actor.objects.get(name="Msg Actor")
        res = self.client.post(reverse("actors:update_actor_view", args=[actor.id]), {"name": "Msg Actor 2", "bio": "b"}, follow=True)
        self.assertContains(res, "Changes to “Msg Actor 2” were saved.")
        res = self.client.post(reverse("actors:add_actor_view"), {"name": ""})
        self.assertContains(res, "alert-danger")
        res = self.client.post(reverse("actors:delete_actor_view", args=[actor.id]), follow=True)
        self.assertContains(res, "“Msg Actor 2” was deleted.")

    def test_actor_search(self):
        url = reverse("actors:all_actors_view")
        res = self.client.get(url, {"search": "had"})
        self.assertEqual(list(res.context["actors"]), [self.lina])
        self.assertContains(self.client.get(url, {"search": "nobody"}), "No actors match")

    def test_cast_links_both_ways(self):
        res = self.client.get(reverse("movies:movie_detail_view", args=[self.night.id]))
        self.assertContains(res, reverse("actors:actor_detail_view", args=[self.lina.id]))
        res = self.client.get(reverse("actors:actor_detail_view", args=[self.lina.id]))
        self.assertContains(res, reverse("movies:movie_detail_view", args=[self.dark.id]))

    def test_post_review_shows_on_movie_and_home(self):
        url = reverse("movies:movie_detail_view", args=[self.diner.id])
        self.client.post(url, {"score": 4, "text": "Very funny!"})
        self.assertEqual(Review.objects.get().movie, self.diner)
        self.assertContains(self.client.get(url), "Very funny!")
        self.assertContains(self.client.get(reverse("main:home_view")), "Very funny!")
        res = self.client.post(url, {"score": 9, "text": ""})
        self.assertEqual(Review.objects.count(), 1)
        self.assertTrue(res.context["review_form"].errors)

    def test_gallery_add_and_remove(self):
        add_url = reverse("movies:add_gallery_image_view", args=[self.night.id])
        self.client.post(add_url, {"image": make_image("a.png")})
        self.client.post(add_url, {"image": make_image("b.png")})
        self.assertEqual(self.night.gallery.count(), 2)
        detail = self.client.get(reverse("movies:movie_detail_view", args=[self.night.id]))
        self.assertEqual(len(detail.context["gallery"]), 2)
        first = self.night.gallery.first()
        self.client.post(reverse("movies:delete_gallery_image_view", args=[self.night.id, first.id]))
        self.assertEqual(self.night.gallery.count(), 1)

    def test_add_edit_delete_movie(self):
        res = self.client.post(reverse("movies:add_movie_view"), {
            "title": "Test Movie", "description": "x", "release_year": 2020, "category": "action",
            "age_rating": "PG", "cast": [self.omar.id], "featured_image": make_image(),
        })
        movie = Movie.objects.get(title="Test Movie")
        self.assertRedirects(res, reverse("movies:movie_detail_view", args=[movie.id]))
        self.assertEqual(list(movie.cast.all()), [self.omar])

        edit_url = reverse("movies:update_movie_view", args=[movie.id])
        self.assertContains(self.client.get(edit_url), 'value="Test Movie"')
        self.client.post(edit_url, {"title": "Edited", "description": "x", "release_year": 2021,
                                    "category": "drama", "age_rating": "R", "cast": [self.lina.id],
                                    "trailer_url": "https://youtu.be/YoHD9XEInc0"})
        movie.refresh_from_db()
        self.assertEqual((movie.title, movie.age_rating), ("Edited", "R"))
        self.assertContains(self.client.get(reverse("movies:movie_detail_view", args=[movie.id])),
                            "youtube-nocookie.com/embed/YoHD9XEInc0")

        delete_url = reverse("movies:delete_movie_view", args=[movie.id])
        confirm = self.client.get(delete_url)
        self.assertContains(confirm, "Edited")
        self.assertContains(confirm, "Cancel")
        self.assertContains(confirm, 'class="navbar')
        self.assertContains(confirm, 'class="footer')
        self.client.post(delete_url)
        self.assertFalse(Movie.objects.filter(pk=movie.pk).exists())

    def test_delete_movie_cascades(self):
        Review.objects.create(movie=self.night, text="t", score=5)
        MovieImage.objects.create(movie=self.night, image=make_image())
        self.night.delete()
        self.assertEqual(Review.objects.count(), 0)
        self.assertEqual(MovieImage.objects.count(), 0)

    def test_add_edit_delete_actor(self):
        self.client.post(reverse("actors:add_actor_view"), {"name": "New Actor", "bio": "b", "avatar": make_image()})
        actor = Actor.objects.get(name="New Actor")
        self.client.post(reverse("actors:update_actor_view", args=[actor.id]), {"name": "Renamed", "bio": "b"})
        actor.refresh_from_db()
        self.assertEqual(actor.name, "Renamed")
        self.assertContains(self.client.get(reverse("actors:delete_actor_view", args=[actor.id])), "Renamed")
        self.client.post(reverse("actors:delete_actor_view", args=[actor.id]))
        self.assertFalse(Actor.objects.filter(pk=actor.pk).exists())

    def test_invalid_movie_form_shows_errors(self):
        res = self.client.post(reverse("movies:add_movie_view"), {"title": "", "release_year": 1500})
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'class="error"')

    def test_home_page_sections(self):
        Review.objects.create(movie=self.dark, text="Scary", score=5)
        res = self.client.get(reverse("main:home_view"))
        self.assertEqual(res.context["top_movies"][0], self.dark)
        self.assertEqual(res.context["top_actors"][0], self.lina)
        for heading in ["Top Rated Movies", "Recently Released", "Top Actors", "Latest Reviews"]:
            self.assertContains(res, heading)

    def test_invalid_trailer_url_rejected(self):
        res = self.client.post(reverse("movies:update_movie_view", args=[self.night.id]), {
            "title": "x", "description": "x", "release_year": 2020, "category": "horror",
            "age_rating": "16+", "trailer_url": "https://example.com/video"})
        self.assertContains(res, "valid YouTube link")

    def test_sorting_and_pagination(self):
        url = reverse("movies:all_movies_view")
        Review.objects.create(movie=self.dark, text="t", score=5)
        res = self.client.get(url, {"sort": "rating"})
        self.assertEqual(list(res.context["movies"])[0], self.dark)
        res = self.client.get(url, {"sort": "oldest"})
        self.assertEqual(list(res.context["movies"])[0], self.dark)
        res = self.client.get(url, {"sort": "title"})
        self.assertEqual(list(res.context["movies"])[0], self.diner)
        for i in range(12):
            Movie.objects.create(title=f"Extra {i}", description="d", release_year=2000, category="drama", age_rating="PG")
        res = self.client.get(url, {"search": "", "page": 3})
        self.assertEqual(res.context["page"].number, 3)
        self.assertEqual(len(res.context["movies"]), 3)  # 15 movies, 6 per page
        self.assertContains(res, "Page 3 of 3")
        self.assertContains(res, "?search=&page=2")  # filters kept in page links

    def test_top_10_only_rated_movies(self):
        Review.objects.create(movie=self.diner, text="t", score=3)
        Review.objects.create(movie=self.night, text="t", score=5)
        res = self.client.get(reverse("movies:top_movies_view"))
        self.assertEqual(list(res.context["movies"]), [self.night, self.diner])

    def test_watchlist_toggle(self):
        toggle = reverse("movies:toggle_watchlist_view", args=[self.night.id])
        self.client.post(toggle, {"next": reverse("movies:watchlist_view")})
        res = self.client.get(reverse("movies:watchlist_view"))
        self.assertEqual(res.context["movies"], [self.night])
        self.client.post(toggle)
        self.assertEqual(self.client.get(reverse("movies:watchlist_view")).context["movies"], [])
        # unsafe redirect targets are ignored
        res = self.client.post(toggle, {"next": "https://evil.example.com/"})
        self.assertRedirects(res, reverse("movies:movie_detail_view", args=[self.night.id]))

    def test_watchlist_toggle_with_javascript_returns_json(self):
        toggle = reverse("movies:toggle_watchlist_view", args=[self.dark.id])
        res = self.client.post(toggle, headers={"X-Requested-With": "fetch"})
        self.assertEqual(res.json(), {"in_watchlist": True, "count": 1})
        res = self.client.post(toggle, headers={"X-Requested-With": "fetch"})
        self.assertEqual(res.json(), {"in_watchlist": False, "count": 0})

    def test_like_toggle_once_per_visitor(self):
        like = reverse("movies:toggle_like_view", args=[self.night.id])
        res = self.client.post(like, headers={"X-Requested-With": "fetch"})
        self.assertEqual(res.json(), {"liked": True, "likes": 1})
        # a second visitor adds another like
        other = self.client_class()
        other.post(like)
        self.night.refresh_from_db()
        self.assertEqual(self.night.likes, 2)
        # the first visitor clicks again -> unlike, not a double like
        res = self.client.post(like, headers={"X-Requested-With": "fetch"})
        self.assertEqual(res.json(), {"liked": False, "likes": 1})
        # without JavaScript it redirects back to the movie page
        res = self.client.post(like)
        self.assertRedirects(res, reverse("movies:movie_detail_view", args=[self.night.id]))
        # sort by most liked
        res = self.client.get(reverse("movies:all_movies_view"), {"sort": "likes"})
        self.assertEqual(list(res.context["movies"])[0], self.night)

    def test_search_suggestions(self):
        url = reverse("movies:search_suggestions_view")
        self.assertEqual(self.client.get(url, {"q": "n"}).json(), {"movies": [], "actors": []})
        data = self.client.get(url, {"q": "night"}).json()
        self.assertEqual({m["title"] for m in data["movies"]}, {"The Night Watchers", "Night Shift Diner"})
        self.assertTrue(all(m["url"].endswith("/detail/") for m in data["movies"]))
        data = self.client.get(url, {"q": "lina"}).json()
        self.assertEqual([a["title"] for a in data["actors"]], ["Lina Haddad"])
        self.assertEqual(data["movies"], [])

    def test_rating_breakdown_and_similar_movies(self):
        Review.objects.create(movie=self.night, text="t", score=5)
        Review.objects.create(movie=self.night, text="t", score=5)
        Review.objects.create(movie=self.night, text="t", score=2)
        res = self.client.get(reverse("movies:movie_detail_view", args=[self.night.id]))
        self.assertEqual(res.context["breakdown"][0], (5, 2, 67))
        self.assertEqual(res.context["breakdown"][3], (2, 1, 33))
        self.assertEqual(list(res.context["similar_movies"]), [self.dark])

    def test_frequent_co_stars(self):
        res = self.client.get(reverse("actors:actor_detail_view", args=[self.lina.id]))
        co_star = res.context["co_stars"][0]
        self.assertEqual((co_star, co_star.shared), (self.omar, 1))

    def test_arabic_language(self):
        self.client.post(reverse("set_language"), {"language": "ar", "next": "/"})
        res = self.client.get(reverse("main:home_view"))
        self.assertContains(res, 'dir="rtl"')
        self.assertContains(res, "الأعلى تقييمًا")
