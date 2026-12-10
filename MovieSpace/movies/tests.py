import io
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from actors.models import Actor
from .models import Movie, MovieImage, Review

TEMP_MEDIA = tempfile.mkdtemp()


def fake_image(name="test.jpg"):
    buffer = io.BytesIO()
    Image.new("RGB", (40, 60), "orange").save(buffer, format="JPEG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/jpeg")


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class MovieSpaceTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.lena = Actor.objects.create(name="Lena Hart", bio="Actor.")
        self.marcus = Actor.objects.create(name="Marcus Vale", bio="Actor.")
        self.horror = Movie.objects.create(title="Night Shift", description="Scary.", release_year=2024,
                                           category="horror", age_rating="16+")
        self.horror18 = Movie.objects.create(title="Whispers in the Night", description="Scarier.", release_year=2020,
                                             category="horror", age_rating="18+")
        self.romance = Movie.objects.create(title="A Night in Lisbon", description="Sweet.", release_year=2023,
                                            category="romance", age_rating="16+")
        self.comedy = Movie.objects.create(title="Laugh Track", description="Funny.", release_year=2021,
                                           category="comedy", age_rating="PG")
        self.horror.cast.set([self.lena])
        self.admin = User.objects.create_user("boss", password="test-pass-123", is_staff=True)
        self.client.force_login(self.admin)
        self.romance.cast.set([self.lena, self.marcus])


    def list_titles(self, **params):
        response = self.client.get(reverse("movies:movie_list"), params)
        self.assertEqual(response.status_code, 200)
        return {movie.title for movie in response.context["movies"]}

    def test_search_is_partial_and_case_insensitive(self):
        self.assertEqual(self.list_titles(q="NIGHT"), {"Night Shift", "Whispers in the Night", "A Night in Lisbon"})

    def test_filters_alone_and_combined_with_search(self):
        self.assertEqual(self.list_titles(category="horror"), {"Night Shift", "Whispers in the Night"})
        self.assertEqual(self.list_titles(age_rating="16+"), {"Night Shift", "A Night in Lisbon"})
        self.assertEqual(self.list_titles(q="night", category="horror", age_rating="16+"), {"Night Shift"})

    def test_filters_stay_selected_and_empty_message(self):
        response = self.client.get(reverse("movies:movie_list"), {"q": "zzz", "category": "horror"})
        self.assertContains(response, 'value="zzz"')
        self.assertContains(response, 'value="horror" checked')
        self.assertContains(response, "No movies match your search")

    def test_actor_search(self):
        response = self.client.get(reverse("actors:actor_list"), {"q": "len"})
        self.assertEqual([a.name for a in response.context["actors"]], ["Lena Hart"])
        response = self.client.get(reverse("actors:actor_list"), {"q": "nobody"})
        self.assertContains(response, "No actors match")


    def test_movie_detail_links_cast_and_actor_links_movies(self):
        response = self.client.get(reverse("movies:movie_detail", args=[self.romance.id]))
        self.assertContains(response, reverse("actors:actor_detail", args=[self.lena.id]))
        response = self.client.get(reverse("actors:actor_detail", args=[self.lena.id]))
        self.assertContains(response, reverse("movies:movie_detail", args=[self.horror.id]))
        self.assertContains(response, reverse("movies:movie_detail", args=[self.romance.id]))

    def test_every_page_has_navigation_and_footer(self):
        urls = [
            reverse("main:home"),
            reverse("movies:movie_list"), reverse("movies:movie_create"),
            reverse("movies:movie_detail", args=[self.horror.id]),
            reverse("movies:movie_update", args=[self.horror.id]),
            reverse("movies:movie_delete", args=[self.horror.id]),
            reverse("actors:actor_list"), reverse("actors:actor_create"),
            reverse("actors:actor_detail", args=[self.lena.id]),
            reverse("actors:actor_update", args=[self.lena.id]),
            reverse("actors:actor_delete", args=[self.lena.id]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'class="navbar"')
                self.assertContains(response, 'class="footer"')


    def test_post_review_shows_on_movie_and_home(self):
        url = reverse("movies:movie_detail", args=[self.comedy.id])
        response = self.client.post(url, {"score": 4, "text": "Really enjoyed it!"}, follow=True)
        self.assertContains(response, "Really enjoyed it!")
        self.assertEqual(self.comedy.reviews.count(), 1)
        home = self.client.get(reverse("main:home"))
        self.assertEqual(home.context["latest_reviews"][0].text, "Really enjoyed it!")

    def test_invalid_review_score_is_rejected(self):
        url = reverse("movies:movie_detail", args=[self.comedy.id])
        response = self.client.post(url, {"score": 9, "text": "x"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["review_form"].errors)
        self.assertEqual(Review.objects.count(), 0)


    def test_create_movie_with_cast_and_image(self):
        response = self.client.post(reverse("movies:movie_create"), {
            "title": "New Film", "description": "Desc", "release_year": 2025,
            "category": "action", "age_rating": "PG-13",
            "cast": [self.lena.id, self.marcus.id], "featured_image": fake_image(),
        })
        movie = Movie.objects.get(title="New Film")
        self.assertRedirects(response, reverse("movies:movie_update", args=[movie.id]))
        self.assertEqual(movie.cast.count(), 2)
        self.assertTrue(movie.featured_image)

    def test_create_movie_shows_errors(self):
        response = self.client.post(reverse("movies:movie_create"), {"title": "", "release_year": 1500})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")
        self.assertContains(response, "Enter a year between 1888")

    def test_gallery_add_and_remove(self):
        url = reverse("movies:gallery_add", args=[self.horror.id])
        self.client.post(url, {"image": fake_image("a.jpg")})
        self.client.post(url, {"image": fake_image("b.jpg")})
        self.assertEqual(self.horror.gallery.count(), 2)
        detail = self.client.get(reverse("movies:movie_detail", args=[self.horror.id]))
        self.assertEqual(len(detail.context["gallery"]), 2)

        image = self.horror.gallery.first()
        self.client.post(reverse("movies:gallery_delete", args=[self.horror.id, image.id]))
        self.assertEqual(self.horror.gallery.count(), 1)
        self.assertFalse(MovieImage.objects.filter(pk=image.id).exists())

    def test_gallery_delete_requires_post(self):
        image = MovieImage.objects.create(movie=self.horror, image=fake_image())
        response = self.client.get(reverse("movies:gallery_delete", args=[self.horror.id, image.id]))
        self.assertEqual(response.status_code, 405)

    def test_edit_and_delete_movie(self):
        url = reverse("movies:movie_update", args=[self.comedy.id])
        self.client.post(url, {"title": "Laugh Track 2", "description": "More.", "release_year": 2022,
                               "category": "comedy", "age_rating": "PG", "cast": [self.marcus.id]})
        self.comedy.refresh_from_db()
        self.assertEqual(self.comedy.title, "Laugh Track 2")

        Review.objects.create(movie=self.comedy, score=3, text="ok")
        response = self.client.get(reverse("movies:movie_delete", args=[self.comedy.id]))
        self.assertContains(response, "Laugh Track 2")
        self.assertContains(response, "Cancel")
        self.client.post(reverse("movies:movie_delete", args=[self.comedy.id]))
        self.assertFalse(Movie.objects.filter(pk=self.comedy.id).exists())
        self.assertEqual(Review.objects.count(), 0)

    def test_create_edit_delete_actor(self):
        self.client.post(reverse("actors:actor_create"), {"name": "New Actor", "bio": "Bio", "avatar": fake_image()})
        actor = Actor.objects.get(name="New Actor")
        self.assertTrue(actor.avatar)

        self.client.post(reverse("actors:actor_update", args=[actor.id]), {"name": "Renamed", "bio": "Bio 2"})
        actor.refresh_from_db()
        self.assertEqual(actor.name, "Renamed")
        self.assertTrue(actor.avatar)

        self.client.post(reverse("actors:actor_delete", args=[actor.id]))
        self.assertFalse(Actor.objects.filter(pk=actor.id).exists())


    def test_trailer_link_is_embedded(self):
        self.horror.trailer_url = "https://youtu.be/Qwe6qXFTdgc"
        self.horror.save()
        response = self.client.get(reverse("movies:movie_detail", args=[self.horror.id]))
        self.assertContains(response, "https://www.youtube-nocookie.com/embed/Qwe6qXFTdgc")
        self.assertContains(response, "Watch trailer")

    def test_no_trailer_button_without_link(self):
        response = self.client.get(reverse("movies:movie_detail", args=[self.comedy.id]))
        self.assertNotContains(response, "Watch trailer")

    def test_trailer_must_be_youtube(self):
        response = self.client.post(reverse("movies:movie_update", args=[self.comedy.id]), {
            "title": "Laugh Track", "description": "Funny.", "release_year": 2021,
            "category": "comedy", "age_rating": "PG", "trailer_url": "https://vimeo.com/12345",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter a YouTube link")

    def test_home_top_actors_ranked_by_movie_count(self):
        response = self.client.get(reverse("main:home"))
        self.assertEqual(response.context["top_actors"][0], self.lena)


class ImdbFieldTests(TestCase):
    def form(self, **extra):
        from .forms import MovieForm
        data = {"title": "Test", "description": "Desc", "release_year": "2000",
                "category": "drama", "age_rating": "PG", **extra}
        return MovieForm(data=data)

    def test_imdb_link_is_reduced_to_the_id(self):
        form = self.form(imdb_id="https://www.imdb.com/title/tt0111161/?ref_=nv", imdb_rating="9.3")
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["imdb_id"], "tt0111161")

    def test_rating_must_be_between_1_and_10(self):
        self.assertFalse(self.form(imdb_rating="11").is_valid())
        self.assertFalse(self.form(imdb_id="not-an-id").is_valid())


class ImdbRefreshTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_user("boss", password="test-pass-123", is_staff=True))

    def test_button_updates_ratings_from_the_imdb_file(self):
        import gzip
        from unittest import mock
        movie = Movie.objects.create(title="Shawshank", description="d", release_year=1994,
                                     category="drama", age_rating="16+", imdb_id="tt0111161", imdb_rating="8.0")
        fake_file = io.BytesIO(gzip.compress(b"tconst\taverageRating\tnumVotes\ntt0111161\t9.3\t3000000\n"))
        with mock.patch("urllib.request.urlopen", return_value=fake_file):
            response = self.client.post(reverse("movies:imdb_refresh"), follow=True)
        movie.refresh_from_db()
        self.assertEqual(str(movie.imdb_rating), "9.3")
        self.assertContains(response, "IMDb ratings are up to date.")

    def test_refresh_needs_post(self):
        self.assertEqual(self.client.get(reverse("movies:imdb_refresh")).status_code, 405)


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class PosterColorAndSearchTests(TestCase):
    def make_movie(self, title, color=None, **extra):
        movie = Movie(title=title, description="d", release_year=2010, category="drama", age_rating="PG", **extra)
        if color:
            buffer = io.BytesIO()
            Image.new("RGB", (40, 60), color).save(buffer, format="PNG")
            movie.featured_image = SimpleUploadedFile("p.png", buffer.getvalue(), content_type="image/png")
        movie.save()
        return movie

    def test_theme_colour_comes_from_the_poster(self):
        movie = self.make_movie("Red Poster", color=(200, 20, 30))
        r, g, b = (int(movie.theme_color[i:i + 2], 16) for i in (1, 3, 5))
        self.assertGreater(r, g + 60)
        self.assertIn("--accent: " + movie.theme_color, movie.theme_style)

    def test_light_colour_gets_dark_button_text_and_no_poster_means_no_theme(self):
        yellow = self.make_movie("Yellow Poster", color=(240, 220, 40))
        self.assertIn("--on-accent: #0b0b14", yellow.theme_style)
        self.assertEqual(self.make_movie("No Poster").theme_style, "")

    def test_movie_page_uses_the_theme(self):
        movie = self.make_movie("Red Poster", color=(200, 20, 30))
        response = self.client.get(reverse("movies:movie_detail", args=[movie.id]))
        self.assertContains(response, f'style="--accent: {movie.theme_color}')

    def test_quick_search_returns_movies_and_actors_as_json(self):
        movie = self.make_movie("The Long Night", imdb_rating="8.1")
        actor = Actor.objects.create(name="Nina Longwood", bio="b")
        movie.cast.add(actor)
        data = self.client.get(reverse("main:search"), {"q": "LONG"}).json()
        self.assertEqual([m["title"] for m in data["movies"]], ["The Long Night"])
        self.assertEqual(data["movies"][0]["imdb"], "8.1")
        self.assertEqual(data["movies"][0]["url"], reverse("movies:movie_detail", args=[movie.id]))
        self.assertEqual([a["name"] for a in data["actors"]], ["Nina Longwood"])
        self.assertEqual(data["actors"][0]["movies"], 1)

    def test_quick_search_with_no_query_or_no_match(self):
        self.assertEqual(self.client.get(reverse("main:search")).json()["movies"], [])
        self.assertEqual(self.client.get(reverse("main:search"), {"q": "zzz"}).json(), {"query": "zzz", "movies": [], "actors": []})


class FavoritesTests(TestCase):
    def setUp(self):
        self.first = Movie.objects.create(title="First Light", description="d", release_year=2001, category="drama", age_rating="PG")
        self.second = Movie.objects.create(title="Second Wind", description="d", release_year=2002, category="action", age_rating="PG")

    def toggle(self, movie, **data):
        return self.client.post(reverse("movies:favorite_toggle", args=[movie.id]), data)

    def test_add_and_remove_a_favorite(self):
        response = self.toggle(self.first)
        self.assertRedirects(response, reverse("movies:movie_detail", args=[self.first.id]))
        page = self.client.get(reverse("movies:favorites"))
        self.assertContains(page, "First Light")
        self.assertNotContains(page, "Second Wind")
        self.toggle(self.first)
        self.assertContains(self.client.get(reverse("movies:favorites")), "No favorites yet")

    def test_newest_favorite_is_first_and_navbar_shows_count(self):
        self.toggle(self.first)
        self.toggle(self.second)
        page = self.client.get(reverse("movies:favorites")).content.decode()
        grid = page[page.index('class="grid grid-movies"'):]
        self.assertLess(grid.index("Second Wind"), grid.index("First Light"))
        self.assertIn('<span class="nav-count">2</span>', page)

    def test_movie_page_shows_the_right_button(self):
        detail = reverse("movies:movie_detail", args=[self.first.id])
        self.assertContains(self.client.get(detail), "Add to favorites")
        self.toggle(self.first)
        self.assertContains(self.client.get(detail), "In favorites")

    def test_deleted_movie_disappears_from_favorites(self):
        self.toggle(self.first)
        self.first.delete()
        self.assertContains(self.client.get(reverse("movies:favorites")), "No favorites yet")

    def test_toggle_needs_post_and_only_redirects_inside_the_site(self):
        self.assertEqual(self.client.get(reverse("movies:favorite_toggle", args=[self.first.id])).status_code, 405)
        response = self.toggle(self.first, next="https://evil.example.com/")
        self.assertRedirects(response, reverse("movies:movie_detail", args=[self.first.id]))
        response = self.toggle(self.first, next=reverse("movies:favorites"))
        self.assertRedirects(response, reverse("movies:favorites"))

    def test_favorites_belong_to_each_visitor(self):
        self.toggle(self.first)
        from django.test import Client
        self.assertContains(Client().get(reverse("movies:favorites")), "No favorites yet")


class LanguageTests(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(title="First Light", description="d", release_year=2001, category="drama", age_rating="PG")

    def switch(self, language, next_url="/"):
        return self.client.post(reverse("set_language"), {"language": language, "next": next_url})

    def test_english_is_the_default(self):
        page = self.client.get(reverse("main:home"))
        self.assertContains(page, '<html lang="en" dir="ltr"')
        self.assertContains(page, 'value="ar"')

    def test_switch_to_arabic_and_back(self):
        response = self.switch("ar", reverse("movies:movie_list"))
        self.assertRedirects(response, reverse("movies:movie_list"))
        page = self.client.get(reverse("movies:movie_list"))
        self.assertContains(page, '<html lang="ar" dir="rtl"')
        self.assertContains(page, "كل الأفلام")
        self.assertContains(page, "دراما")
        self.assertContains(page, "First Light")
        self.switch("en")
        self.assertContains(self.client.get(reverse("movies:movie_list")), "All Movies")

    def test_arabic_plurals_and_messages(self):
        self.switch("ar")
        Movie.objects.create(title="Second Wind", description="d", release_year=2002, category="action", age_rating="PG")
        self.assertContains(self.client.get(reverse("movies:movie_list")), "فيلمان.")
        response = self.client.post(reverse("movies:favorite_toggle", args=[self.movie.id]), follow=True)
        self.assertContains(response, "تمت إضافة “First Light” إلى مفضلتك.")

    def test_back_to_top_button_and_script_strings(self):
        page = self.client.get(reverse("main:home"))
        self.assertContains(page, 'href="#top" data-to-top')
        self.assertContains(page, 'id="ui-strings"')
        self.switch("ar")
        self.assertContains(self.client.get(reverse("main:home")), "العودة للأعلى")


class ListPagesTests(TestCase):
    def setUp(self):
        categories = ["action", "horror", "comedy", "drama"]
        for number in range(14):
            Movie.objects.create(title=f"Movie {number:02}", description="d", release_year=2000 + number,
                                 category=categories[number % 4], age_rating="PG")
        for number in range(8):
            Actor.objects.create(name=f"Actor {number}", bio="b")

    def titles(self, **params):
        return [movie.title for movie in self.client.get(reverse("movies:movie_list"), params).context["movies"]]

    def test_movies_show_six_per_page(self):
        response = self.client.get(reverse("movies:movie_list"))
        self.assertEqual(len(response.context["movies"]), 6)
        self.assertEqual(response.context["page_obj"].paginator.num_pages, 3)
        self.assertContains(response, "14 movies found.")
        self.assertEqual(len(self.titles(page=3)), 2)
        self.assertEqual(self.titles(page=99), self.titles(page=3))
        self.assertEqual(self.titles(page="abc"), self.titles())

    def test_actors_show_six_per_page(self):
        response = self.client.get(reverse("actors:actor_list"))
        self.assertEqual(len(response.context["actors"]), 6)
        self.assertEqual(len(self.client.get(reverse("actors:actor_list"), {"page": 2}).context["actors"]), 2)

    def test_filter_by_more_than_one_category(self):
        response = self.client.get(reverse("movies:movie_list"), {"category": ["horror", "action"]})
        page = response.context["page_obj"]
        self.assertEqual(page.paginator.count, 8)
        self.assertEqual({m.category for m in page.paginator.object_list}, {"horror", "action"})
        self.assertContains(response, 'value="horror" checked')
        self.assertContains(response, 'value="action" checked')
        self.assertNotContains(response, 'value="drama" checked')

    def test_page_links_keep_the_filters(self):
        response = self.client.get(reverse("movies:movie_list"), {"category": ["horror", "action"]})
        self.assertContains(response, "?category=horror&amp;category=action&amp;page=2")

    def test_cards_and_detail_show_the_review_average(self):
        movie = Movie.objects.get(title="Movie 13")
        Review.objects.create(movie=movie, score=5, text="a")
        Review.objects.create(movie=movie, score=4, text="b")
        listing = self.client.get(reverse("movies:movie_list"))
        self.assertContains(listing, "<strong>4.5</strong>")
        self.assertContains(listing, "(2 reviews)")
        self.assertContains(listing, "No reviews yet")
        detail = self.client.get(reverse("movies:movie_detail", args=[movie.id]))
        self.assertContains(detail, "Average rating")
        self.assertContains(detail, "Based on 2 reviews")


class AuthTests(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(title="Night Shift", description="Scary.", release_year=2024,
                                          category="horror", age_rating="16+")
        self.member = User.objects.create_user("member", password="test-pass-123")

    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(reverse("accounts:signup"), {
            "username": "newfan", "email": "", "password1": "Strong-pass-987", "password2": "Strong-pass-987",
        }, follow=True)
        self.assertTrue(User.objects.filter(username="newfan").exists())
        self.assertTrue(response.context["user"].is_authenticated)
        self.assertContains(response, "Your account is ready.")

    def test_login_and_logout(self):
        response = self.client.post(reverse("accounts:login"), {"username": "member", "password": "test-pass-123"}, follow=True)
        self.assertTrue(response.context["user"].is_authenticated)
        response = self.client.post(reverse("accounts:logout"), follow=True)
        self.assertFalse(response.context["user"].is_authenticated)

    def test_wrong_password_is_rejected(self):
        response = self.client.post(reverse("accounts:login"), {"username": "member", "password": "nope"})
        self.assertFalse(response.context["user"].is_authenticated)
        self.assertContains(response, "Wrong username or password.")

    def test_login_redirects_to_next(self):
        url = reverse("movies:movie_detail", args=[self.movie.id])
        response = self.client.post(reverse("accounts:login"), {"username": "member", "password": "test-pass-123", "next": url})
        self.assertRedirects(response, url)

    def test_guest_sees_signup_prompt_and_cannot_review(self):
        url = reverse("movies:movie_detail", args=[self.movie.id])
        page = self.client.get(url)
        self.assertContains(page, "Want to rate this movie?")
        self.assertNotContains(page, "Post review")
        response = self.client.post(url, {"score": 5, "text": "Hi"})
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)
        self.assertEqual(Review.objects.count(), 0)

    def test_review_is_linked_to_the_user(self):
        self.client.force_login(self.member)
        url = reverse("movies:movie_detail", args=[self.movie.id])
        response = self.client.post(url, {"score": 4, "text": "Great!"}, follow=True)
        self.assertEqual(Review.objects.get().user, self.member)
        self.assertContains(response, "member")

    def test_only_admins_can_manage_movies(self):
        urls = [reverse("movies:movie_create"), reverse("movies:movie_update", args=[self.movie.id]),
                reverse("movies:movie_delete", args=[self.movie.id])]
        for url in urls:
            response = self.client.get(url)
            self.assertIn(reverse("accounts:login"), response.url)
        self.client.force_login(self.member)
        for url in urls:
            self.assertRedirects(self.client.get(url), reverse("movies:movie_list"))
        self.client.post(reverse("movies:movie_delete", args=[self.movie.id]))
        self.assertTrue(Movie.objects.filter(pk=self.movie.id).exists())
        self.assertNotContains(self.client.get(reverse("movies:movie_detail", args=[self.movie.id])), "Delete")
        admin = User.objects.create_user("boss", password="test-pass-123", is_staff=True)
        self.client.force_login(admin)
        self.assertEqual(self.client.get(urls[0]).status_code, 200)
        self.assertContains(self.client.get(reverse("movies:movie_detail", args=[self.movie.id])), "Delete")
