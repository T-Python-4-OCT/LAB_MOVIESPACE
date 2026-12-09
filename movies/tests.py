from django.contrib.auth import get_user_model
import gzip
from decimal import Decimal
from io import BytesIO, StringIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from actors.models import Actor

from .forms import MovieForm
from .models import Movie, MovieImage, Review


def upload(name="image.png"):
    output = BytesIO()
    Image.new("RGB", (30, 30), "blue").save(output, "PNG")
    return SimpleUploadedFile(name, output.getvalue(), content_type="image/png")


class MovieSpaceTests(TestCase):
    def test_top_ten_uses_imdb_and_breaks_ties_by_votes(self):
        films = [Movie.objects.create(
            title=f"Ranked {index}", description="A story.", release_year=2020,
            category="Drama", age_rating="PG", featured_image="movies/poster.jpg",
            imdb_rating=Decimal("8.0") + Decimal(index) / 10,
            imdb_votes=100 + index,
        ) for index in range(12)]
        films[0].imdb_rating = Decimal("9.1")
        films[0].imdb_votes = 9999
        films[0].save()
        Review.objects.create(movie=films[1], score=5, text="Great community review")
        response = self.client.get(reverse("top_movies"))
        ranked = list(response.context["movies"])
        self.assertEqual(len(ranked), 10)
        self.assertEqual(ranked[:2], [films[0], films[11]])
        self.assertNotIn(films[1], ranked)
        self.assertEqual(ranked, sorted(ranked, key=lambda movie: (-movie.imdb_rating, -movie.imdb_votes, movie.title)))
        self.assertContains(response, 'aria-label="Rank 10"')
        self.assertContains(response, 'data-watch-toggle=')
        self.assertContains(response, "Snapshot ratings")

    def test_top_ten_has_an_empty_state_without_imdb_ratings(self):
        Movie.objects.update(imdb_rating=None)
        response = self.client.get(reverse("top_movies"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The rankings are on their way.")
        self.assertFalse(response.context["movies"])

    def test_movie_pagination_preserves_filters_and_order(self):
        Movie.objects.bulk_create([
            Movie(title=f"Page film {index:02}", description="A story.",
                  release_year=2000 + index, category="Drama", age_rating="PG",
                  featured_image="movies/poster.jpg")
            for index in range(14)
        ])
        params = {"q": "Page film", "category": "Drama", "sort": "title"}
        first = self.client.get(reverse("movie_list"), params)
        self.assertEqual(len(first.context["movies"]), 10)
        self.assertEqual(first.context["page_obj"].paginator.count, 14)
        self.assertEqual(first.context["movies"][0].title, "Page film 00")
        self.assertContains(first, "q=Page+film&amp;category=Drama&amp;sort=title&amp;page=2")
        second = self.client.get(reverse("movie_list"), {**params, "page": 2})
        self.assertEqual([movie.title for movie in second.context["movies"]], ["Page film 10", "Page film 11", "Page film 12", "Page film 13"])
        invalid = self.client.get(reverse("movie_list"), {**params, "page": "bad"})
        self.assertEqual(invalid.context["page_obj"].number, 1)

    def test_quick_preview_returns_current_movie_and_scene(self):
        movie = Movie.objects.create(
            title="Interstellar", description="A journey beyond Earth.",
            release_year=2014, category="Science Fiction", age_rating="PG-13",
            runtime_minutes=169, imdb_rating=Decimal("8.7"),
            featured_image="movies/poster.jpg",
        )
        MovieImage.objects.create(movie=movie, image="gallery/scene.jpg")
        response = self.client.get(reverse("movie_preview", args=[movie.pk]))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["id"], str(movie.pk))
        self.assertEqual(data["runtime"], "2h 49m")
        self.assertEqual(data["rating"], "8.7")
        self.assertTrue(data["backdrop"].endswith("gallery/scene.jpg"))
        self.assertEqual(data["trailer"], "https://www.youtube.com/watch?v=zSWdZVtXT7E")
        self.assertEqual(data["url"], reverse("movie_detail", args=[movie.pk]))

    def test_quick_preview_handles_missing_optional_data(self):
        movie = Movie.objects.create(
            title="New film", description="A new story.", release_year=2026,
            category="Drama", age_rating="PG", featured_image="movies/new.jpg",
        )
        response = self.client.get(reverse("movie_preview", args=[movie.pk]))
        for key in ("backdrop", "trailer", "rating", "runtime"):
            self.assertEqual(response.json()[key], "")
        self.assertEqual(self.client.post(reverse("movie_preview", args=[movie.pk])).status_code, 405)
        self.assertEqual(self.client.get(reverse("movie_preview", args=[999999])).status_code, 404)

    def test_suggestions_work_from_one_character(self):
        response = self.client.get(reverse("search_suggestions"), {"q": "n"})
        self.assertEqual(response.status_code, 200)
        results = response.json()["results"]
        titles = {result["title"] for result in results}
        self.assertIn(self.movie.title, titles)
        self.assertIn(self.other.title, titles)
        self.assertIn(self.actor.name, titles)
        movie = next(result for result in results if result["title"] == self.movie.title)
        self.assertEqual(movie["url"], reverse("movie_detail", args=[self.movie.pk]))
        self.assertEqual(movie["image"], self.movie.featured_image.url)
        self.assertEqual(movie["year"], self.movie.release_year)
        actor = next(result for result in results if result["type"] == "Actor")
        self.assertEqual(actor["url"], reverse("actor_detail", args=[self.actor.pk]))
        results = self.client.get(reverse("search_suggestions"), {"q": " aYA "}).json()["results"]
        self.assertEqual([result["title"] for result in results], [self.actor.name])

    def test_suggestions_are_bounded_and_read_only(self):
        for index in range(8):
            Movie.objects.create(
                title=f"Night extra {index}", description="A matching film",
                release_year=2025, category="Drama", age_rating="PG",
                featured_image=upload(),
            )
            Actor.objects.create(name=f"Night actor {index}", bio="A performer", avatar=upload())
        results = self.client.get(reverse("search_suggestions"), {"q": "night"}).json()["results"]
        self.assertEqual(sum(result["type"] == "Movie" for result in results), 6)
        self.assertEqual(sum(result["type"] == "Actor" for result in results), 4)
        self.assertEqual(self.client.post(reverse("search_suggestions")).status_code, 405)

    def test_suggestions_empty_and_no_match(self):
        for query in ("", "   ", "zzzz-no-match"):
            response = self.client.get(reverse("search_suggestions"), {"q": query})
            self.assertEqual(response.json(), {"results": []})
        response = self.client.get(reverse("home"))
        self.assertContains(response, 'role="combobox"')
        self.assertContains(response, 'aria-controls="discovery-suggestions"')
        self.assertContains(response, 'static/search.js?v=')

    def test_discovery_search_matches_movies_and_actors(self):
        actor = Actor.objects.create(name="Night Performer", bio="A matching actor", avatar=upload())
        response = self.client.get(reverse("search"), {"q": "nIgHt"})
        self.assertEqual(set(response.context["movies"]), {self.movie, self.other})
        self.assertEqual(list(response.context["actors"]), [actor])
        self.assertContains(response, 'value="nIgHt"')
        self.assertContains(response, reverse("movie_detail", args=[self.movie.pk]))
        self.assertContains(response, reverse("actor_detail", args=[actor.pk]))
        response = self.client.get(reverse("search"), {"q": " aYA "})
        self.assertEqual(list(response.context["actors"]), [self.actor])
        self.assertFalse(response.context["movies"])
        self.assertEqual(response.context["q"], "aYA")

    def test_discovery_search_empty_and_no_match_states(self):
        for query in ("", "   "):
            response = self.client.get(reverse("search"), {"q": query})
            self.assertContains(response, "What are you looking for?")
            self.assertFalse(response.context["movies"])
            self.assertFalse(response.context["actors"])
        response = self.client.get(reverse("search"), {"q": "no-matches-123"})
        self.assertContains(response, "No movies match this title.")
        self.assertContains(response, "No actors match this name.")
        self.assertContains(response, "Clear search")
        response = self.client.get(reverse("search"), {"q": '<script>alert("x")</script>'})
        self.assertNotContains(response, '<script>alert("x")</script>')
        self.assertContains(response, "&lt;script&gt;")

    def test_home_has_discovery_search_without_changing_carousel(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, 'action="/search/"')
        self.assertContains(response, 'role="search"')
        self.assertContains(response, 'name="q"')
        self.assertContains(response, "data-carousel")

    def test_gallery_uploads_do_not_change_opening_carousel_films(self):
        self.movie.title = "Interstellar"
        self.movie.save()
        self.other.title = "Inception"
        self.other.save()
        newest = Movie.objects.create(
            title="Oppenheimer", description="A recent release", release_year=2023,
            category="Drama", age_rating="18+", featured_image=upload(),
        )
        before = self.client.get(reverse("home")).context["slides"]
        MovieImage.objects.create(movie=newest, image=upload("new-gallery.png"))
        after = self.client.get(reverse("home")).context["slides"]
        self.assertEqual([slide["movie"].pk for slide in before], [slide["movie"].pk for slide in after])
        self.assertEqual([slide["movie"].title for slide in after[:2]], ["Interstellar", "Inception"])

    def test_runtime_formatting(self):
        for minutes, expected in [
            (None, ""),
            (45, "45 min"),
            (60, "1h"),
            (169, "2h 49m"),
            (180, "3h"),
        ]:
            with self.subTest(minutes=minutes):
                self.movie.runtime_minutes = minutes
                self.assertEqual(self.movie.runtime_display, expected)

    def test_runtime_can_be_saved_edited_and_displayed(self):
        data = {
            "title": self.movie.title,
            "description": self.movie.description,
            "release_year": self.movie.release_year,
            "category": self.movie.category,
            "age_rating": self.movie.age_rating,
            "runtime_minutes": 169,
        }
        url = reverse("movie_edit", args=[self.movie.pk])
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.runtime_minutes, 169)
        self.assertContains(self.client.get(reverse("movie_list")), "169 min")
        self.assertContains(
            self.client.get(reverse("movie_detail", args=[self.movie.pk])),
            "2h 49m (169 min)",
        )
        self.assertContains(self.client.get(url), 'value="169"')
        data["runtime_minutes"] = 120
        self.client.post(url, data)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.runtime_display, "2h")

    def test_runtime_validation_and_optional_unknown_value(self):
        data = {
            "title": self.movie.title,
            "description": self.movie.description,
            "release_year": self.movie.release_year,
            "category": self.movie.category,
            "age_rating": self.movie.age_rating,
        }
        for invalid in (0, -1, "1.5", "not a number"):
            with self.subTest(runtime=invalid):
                form = MovieForm(
                    {**data, "runtime_minutes": invalid}, instance=self.movie
                )
                self.assertFalse(form.is_valid())
                self.assertIn("runtime_minutes", form.errors)
        form = MovieForm(data, instance=self.movie)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertIsNone(form.cleaned_data["runtime_minutes"])
        self.assertNotContains(
            self.client.get(reverse("movie_detail", args=[self.movie.pk])),
            'title="Runtime"',
        )

    def setUp(self):
        self.admin = get_user_model().objects.create_user(username="test_admin", is_staff=True)
        self.client.force_login(self.admin)
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        setting = override_settings(MEDIA_ROOT=self.directory.name)
        setting.enable()
        self.addCleanup(setting.disable)
        self.actor = Actor.objects.create(
            name="Maya Chen", bio="A performer.", avatar=upload()
        )
        self.movie = Movie.objects.create(
            title="Night Passage",
            description="A mysterious train.",
            release_year=2025,
            category="Horror",
            age_rating="16+",
            featured_image=upload(),
        )
        self.other = Movie.objects.create(
            title="Night Garden",
            description="A peaceful garden.",
            release_year=2024,
            category="Drama",
            age_rating="PG",
            featured_image=upload(),
        )
        self.movie.cast.add(self.actor)
        self.other.cast.add(self.actor)

    def test_search_filters_reset_and_actor_links(self):
        response = self.client.get(
            reverse("movie_list"),
            {"q": "nIgHt", "category": "Horror", "age_rating": "16+"},
        )
        self.assertContains(response, "Night Passage")
        self.assertNotContains(response, "Night Garden")
        self.assertContains(response, 'value="nIgHt"')
        self.assertContains(
            response, '<input type="checkbox" name="category" value="Horror" checked>', html=True
        )
        self.assertContains(self.client.get(reverse("movie_list")), "Night Garden")
        self.assertContains(
            self.client.get(reverse("actor_list"), {"q": "aYA"}), "Maya Chen"
        )
        self.assertContains(
            self.client.get(reverse("actor_list"), {"q": "zzzz"}), "No actors found"
        )
        self.assertContains(
            self.client.get(reverse("movie_list"), {"q": "zzzz"}), "No movies found"
        )
        self.assertContains(
            self.client.get(reverse("movie_detail", args=[self.movie.pk])),
            reverse("actor_detail", args=[self.actor.pk]),
        )
        response = self.client.get(reverse("actor_detail", args=[self.actor.pk]))
        self.assertContains(response, "Night Passage")
        self.assertContains(response, "Night Garden")

    def test_review_validation_and_latest(self):
        url = reverse("movie_detail", args=[self.movie.pk])
        self.client.post(url, {"score": 6, "text": "Invalid"})
        self.assertFalse(Review.objects.exists())
        self.client.post(url, {"score": 5, "text": "A mesmerizing journey."})
        self.assertEqual(self.movie.reviews.count(), 1)
        self.assertEqual(self.other.reviews.count(), 0)
        self.assertContains(self.client.get(url), "A mesmerizing journey.")
        self.assertContains(self.client.get(reverse("home")), "A mesmerizing journey.")

    def test_gallery_upload_remove_and_ownership(self):
        url = reverse("gallery_add", args=[self.movie.pk])
        for i in range(2):
            self.assertEqual(
                self.client.post(url, {"image": upload(f"scene{i}.png")}).status_code,
                302,
            )
        self.assertEqual(self.movie.gallery.count(), 2)
        picture = self.movie.gallery.first()
        wrong = reverse("gallery_delete", args=[self.other.pk, picture.pk])
        self.assertEqual(self.client.post(wrong).status_code, 404)
        remove = reverse("gallery_delete", args=[self.movie.pk, picture.pk])
        self.assertEqual(self.client.get(remove).status_code, 405)
        self.client.post(remove)
        self.assertEqual(self.movie.gallery.count(), 1)
        self.assertContains(
            self.client.get(reverse("movie_detail", args=[self.movie.pk])),
            "gallery image 1",
        )

    def test_crud_and_confirmation(self):
        self.client.post(
            reverse("actor_add"),
            {"name": "New Actor", "bio": "New biography", "avatar": upload()},
        )
        actor = Actor.objects.get(name="New Actor")
        self.client.post(
            reverse("actor_edit", args=[actor.pk]),
            {"name": "Edited Actor", "bio": "Edited biography"},
        )
        actor.refresh_from_db()
        self.assertEqual(actor.name, "Edited Actor")
        data = {
            "title": "Sample",
            "description": "Sample story",
            "release_year": 2026,
            "category": "Comedy",
            "age_rating": "G",
            "cast": [actor.pk],
            "featured_image": upload(),
        }
        self.client.post(reverse("movie_add"), data)
        movie = Movie.objects.get(title="Sample")
        self.assertIn(actor, movie.cast.all())
        data.pop("featured_image")
        data["title"] = "Edited Sample"
        self.client.post(reverse("movie_edit", args=[movie.pk]), data)
        movie.refresh_from_db()
        self.assertEqual(movie.title, "Edited Sample")
        Review.objects.create(movie=movie, text="Good", score=4)
        MovieImage.objects.create(movie=movie, image=upload())
        for kind, item in [("movie", movie), ("actor", actor)]:
            url = reverse(f"{kind}_delete", args=[item.pk])
            response = self.client.get(url)
            self.assertContains(response, str(item))
            self.assertContains(response, "Cancel")
            self.assertContains(response, "<footer")
            self.client.post(url)
        self.assertFalse(Review.objects.filter(movie_id=movie.pk).exists())
        self.assertFalse(MovieImage.objects.filter(movie_id=movie.pk).exists())

    def test_all_pages_share_navigation_and_footer(self):
        urls = ["home", "movie_list", "movie_add", "actor_list", "actor_add"]
        urls = [reverse(name) for name in urls] + [
            reverse(name, args=[pk])
            for name, pk in [
                ("movie_detail", self.movie.pk),
                ("movie_edit", self.movie.pk),
                ("movie_delete", self.movie.pk),
                ("actor_detail", self.actor.pk),
                ("actor_edit", self.actor.pk),
                ("actor_delete", self.actor.pk),
            ]
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "<nav")
                self.assertContains(response, "<footer")

    def test_csrf_required(self):
        from django.test import Client

        response = Client(enforce_csrf_checks=True).post(
            reverse("movie_delete", args=[self.movie.pk])
        )
        self.assertEqual(response.status_code, 403)

    def test_imdb_import_keeps_community_ratings_separate(self):
        self.movie.title = "Interstellar"
        self.movie.save()
        Review.objects.create(
            movie=self.movie, score=3, text="A local community review."
        )
        dataset = gzip.compress(
            b"tconst\taverageRating\tnumVotes\ntt0816692\t8.7\t2000000\n"
        )
        with patch(
            "movies.management.commands.update_imdb_ratings.urlopen",
            return_value=BytesIO(dataset),
        ):
            call_command("update_imdb_ratings", stdout=StringIO())
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.imdb_rating, Decimal("8.7"))
        self.assertEqual(self.movie.imdb_votes, 2000000)
        self.assertEqual(self.movie.reviews.get().score, 3)
        response = self.client.get(reverse("movie_detail", args=[self.movie.pk]))
        self.assertContains(response, "IMDb RATING")
        self.assertContains(response, "MOVIESPACE COMMUNITY")
        self.assertContains(response, "/ 10")
        self.assertContains(response, "/ 5")
        self.assertContains(response, "https://www.imdb.com/title/tt0816692/")

    def test_each_filter_and_combination(self):
        cases = [
            ({"q": "PASS"}, [self.movie]),
            ({"category": "Drama"}, [self.other]),
            ({"age_rating": "16+"}, [self.movie]),
            ({"q": "night", "category": "Drama"}, [self.other]),
            ({"q": "night", "age_rating": "16+"}, [self.movie]),
            ({"category": "Horror", "age_rating": "PG"}, []),
            ({}, [self.movie, self.other]),
        ]
        for query, expected in cases:
            with self.subTest(query=query):
                response = self.client.get(reverse("movie_list"), query)
                self.assertEqual(
                    {m.pk for m in response.context["movies"]}, {m.pk for m in expected}
                )
        response = self.client.get(reverse("movie_list"), {"age_rating": "16+"})
        self.assertContains(
            response, '<option value="16+" selected>16+</option>', html=True
        )

    def test_empty_submissions_show_field_errors(self):
        for name, args, field in [
            ("movie_add", [], "title"),
            ("actor_add", [], "name"),
            ("movie_detail", [self.movie.pk], "text"),
        ]:
            with self.subTest(view=name):
                response = self.client.post(reverse(name, args=args), {})
                self.assertEqual(response.status_code, 200)
                self.assertIn(field, response.context["form"].errors)
                self.assertContains(response, "This field is required.")

    def test_replacing_featured_image_and_avatar(self):
        old_poster = self.movie.featured_image.name
        data = {
            "title": self.movie.title,
            "description": "Updated",
            "release_year": 2025,
            "category": "Horror",
            "age_rating": "16+",
            "cast": [self.actor.pk],
            "featured_image": upload("replacement-poster.png"),
        }
        response = self.client.post(reverse("movie_edit", args=[self.movie.pk]), data)
        self.assertEqual(response.status_code, 302)
        self.movie.refresh_from_db()
        self.assertNotEqual(self.movie.featured_image.name, old_poster)
        self.assertContains(
            self.client.get(reverse("movie_detail", args=[self.movie.pk])),
            self.movie.featured_image.url,
        )
        old_avatar = self.actor.avatar.name
        response = self.client.post(
            reverse("actor_edit", args=[self.actor.pk]),
            {
                "name": self.actor.name,
                "bio": "Updated bio",
                "avatar": upload("replacement-avatar.png"),
            },
        )
        self.assertEqual(response.status_code, 302)
        self.actor.refresh_from_db()
        self.assertNotEqual(self.actor.avatar.name, old_avatar)
        self.assertContains(
            self.client.get(reverse("actor_detail", args=[self.actor.pk])),
            self.actor.avatar.url,
        )

    def test_invalid_uploads_and_movie_fields(self):
        response = self.client.post(
            reverse("gallery_add", args=[self.movie.pk]),
            {
                "image": SimpleUploadedFile(
                    "bad.jpg", b"not an image", content_type="image/jpeg"
                )
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertTrue(response.context["gallery_form"].errors)
        self.assertFalse(self.movie.gallery.exists())
        response = self.client.post(
            reverse("movie_add"),
            {
                "title": "Invalid movie",
                "description": "Bad values",
                "release_year": -1,
                "category": "Invalid",
                "age_rating": "Invalid",
                "featured_image": upload(),
            },
        )
        self.assertEqual(
            set(response.context["form"].errors),
            {"release_year", "category", "age_rating"},
        )
        self.assertFalse(Movie.objects.filter(title="Invalid movie").exists())
        response = self.client.post(
            reverse("actor_add"),
            {
                "name": "Bad Image",
                "bio": "Bad avatar",
                "avatar": SimpleUploadedFile("bad.png", b"bad"),
            },
        )
        self.assertIn("avatar", response.context["form"].errors)

    def test_review_order_average_and_escaping(self):
        Review.objects.create(movie=self.movie, text="First review", score=1)
        self.client.post(
            reverse("movie_detail", args=[self.movie.pk]),
            {"score": 5, "text": "<script>alert(1)</script> Newest review"},
        )
        response = self.client.get(reverse("movie_detail", args=[self.movie.pk]))
        self.assertEqual(response.context["movie"].average_score, 3)
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertNotContains(response, "<script>alert(1)</script>")
        response = self.client.get(reverse("home"))
        self.assertEqual(
            response.context["reviews"][0].text,
            "<script>alert(1)</script> Newest review",
        )
        self.assertEqual(response.context["movies"][0].pk, self.movie.pk)

    def test_delete_confirmation_is_safe_until_post(self):
        for kind, item in [("movie", self.movie), ("actor", self.actor)]:
            response = self.client.get(reverse(f"{kind}_delete", args=[item.pk]))
            self.assertContains(response, str(item))
            self.assertContains(response, reverse(f"{kind}_detail", args=[item.pk]))
            self.assertTrue(type(item).objects.filter(pk=item.pk).exists())

    def test_actor_deletion_preserves_movies(self):
        self.client.post(reverse("actor_delete", args=[self.actor.pk]))
        self.assertEqual(Movie.objects.count(), 2)
        self.assertFalse(self.movie.cast.exists())

    def test_missing_items_return_404(self):
        for view, args in [
            ("movie_detail", [99999]),
            ("movie_edit", [99999]),
            ("movie_delete", [99999]),
            ("actor_detail", [99999]),
            ("actor_edit", [99999]),
            ("actor_delete", [99999]),
        ]:
            with self.subTest(view=view):
                self.assertEqual(
                    self.client.get(reverse(view, args=args)).status_code, 404
                )

    def test_csrf_successful_form_submission(self):
        from django.test import Client

        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        url = reverse("movie_detail", args=[self.movie.pk])
        client.get(url)
        response = client.post(
            url,
            {
                "score": 4,
                "text": "Submitted with CSRF",
                "csrfmiddlewaretoken": client.cookies["csrftoken"].value,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(self.movie.reviews.filter(text="Submitted with CSRF").exists())

    def test_gallery_rejects_get_and_invalid_upload_has_shared_layout(self):
        self.assertEqual(
            self.client.get(reverse("gallery_add", args=[self.movie.pk])).status_code,
            405,
        )
        response = self.client.post(reverse("gallery_add", args=[self.movie.pk]), {})
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, "<nav", status_code=400)
        self.assertContains(response, "<footer", status_code=400)

    def test_movie_sorting_by_year_name_and_both_rating_scales(self):
        self.movie.imdb_rating = Decimal("7.5")
        self.movie.save()
        self.other.imdb_rating = Decimal("9.0")
        self.other.save()
        unrated = Movie.objects.create(
            title="alpha",
            description="An unrated film",
            release_year=2020,
            category="Drama",
            age_rating="PG",
            featured_image=upload(),
        )
        Review.objects.create(movie=self.movie, score=5, text="My favorite")
        Review.objects.create(movie=self.other, score=2, text="Another perspective")
        expectations = {
            "newest": [self.movie, self.other, unrated],
            "title": [unrated, self.other, self.movie],
            "imdb": [self.other, self.movie, unrated],
            "community": [self.movie, self.other, unrated],
        }
        for sort, expected in expectations.items():
            with self.subTest(sort=sort):
                response = self.client.get(reverse("movie_list"), {"sort": sort})
                self.assertEqual(list(response.context["movies"]), expected)
                self.assertEqual(response.context["sort"], sort)

    def test_sorting_combines_with_filters_and_reset(self):
        matching = Movie.objects.create(
            title="Night Harbor",
            description="Another horror film",
            release_year=2018,
            category="Horror",
            age_rating="16+",
            featured_image=upload(),
            imdb_rating=Decimal("9.0"),
        )
        query = {
            "q": "nIgHt",
            "category": "Horror",
            "age_rating": "16+",
            "sort": "imdb",
        }
        response = self.client.get(reverse("movie_list"), query)
        self.assertEqual(list(response.context["movies"]), [matching, self.movie])
        self.assertContains(response, 'value="nIgHt"')
        self.assertContains(
            response,
            '<option value="imdb" selected>Highest IMDb rating</option>',
            html=True,
        )
        reset = self.client.get(reverse("movie_list"))
        self.assertEqual(len(reset.context["movies"]), 3)
        self.assertEqual(reset.context["sort"], "newest")
        invalid = self.client.get(
            reverse("movie_list"), {"sort": "invalid-database-field"}
        )
        self.assertEqual(invalid.status_code, 200)
        self.assertEqual(invalid.context["sort"], "newest")

    def test_similar_movies_match_category_exclude_current_and_limit_results(self):
        matches = []
        for index in range(7):
            matches.append(
                Movie.objects.create(
                    title=f"Similar horror {index}",
                    description="A horror story",
                    release_year=2020,
                    category="Horror",
                    age_rating="16+",
                    featured_image=upload(),
                    imdb_rating=Decimal("7.0") + Decimal(index) / 10,
                )
            )
        response = self.client.get(reverse("movie_detail", args=[self.movie.pk]))
        recommended = list(response.context["similar_movies"])
        self.assertEqual(recommended, list(reversed(matches))[:6])
        self.assertNotIn(self.movie, recommended)
        self.assertNotIn(self.other, recommended)
        self.assertContains(response, "More like this")
        self.assertContains(response, reverse("movie_detail", args=[matches[-1].pk]))

    def test_similar_movies_empty_state_and_invalid_review(self):
        url = reverse("movie_detail", args=[self.movie.pk])
        response = self.client.get(url)
        self.assertFalse(response.context["similar_movies"])
        self.assertContains(response, "This is our only horror film so far.")
        self.assertContains(response, "Explore all movies")
        response = self.client.post(url, {"score": 8, "text": "Invalid score"})
        self.assertTrue(response.context["form"].errors)
        self.assertIn("similar_movies", response.context)
