from io import BytesIO
from PIL import Image
import tempfile
from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from actors.models import Actor
from movies.models import Movie, MovieImage
from reviews.models import Review


class DeliveryWorkflowTests(TestCase):
    def setUp(self):
        self.temp_media = tempfile.TemporaryDirectory()
        self.media_override = override_settings(MEDIA_ROOT=self.temp_media.name)
        self.media_override.enable()
        self.actor = Actor.objects.create(name="Test Actor")
        self.other_actor = Actor.objects.create(name="Remove Actor")
        self.movie = Movie.objects.create(
            title="The Dark Knight", description="Test description", release_year=2008,
            category="Crime", age_rating="PG-13",
        )
        self.movie.cast.add(self.actor)
        self.second_movie = Movie.objects.create(
            title="Inception", description="Another film", release_year=2010,
            category="Sci-Fi", age_rating="PG-13",
        )

    def tearDown(self):
        self.media_override.disable()
        self.temp_media.cleanup()

    def image_upload(self, name):
        image = Image.new("RGB", (2, 2), color="navy")
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")

    def test_movie_search_filters_and_reset(self):
        response = self.client.get("/movies/", {"q": "Dark", "category": "Crime", "age_rating": "PG-13"})
        self.assertContains(response, "Reset")
        self.assertContains(response, "The Dark Knight")
        self.assertNotContains(response, "Inception")

        response = self.client.get("/movies/", {"category": ["Crime", "Sci-Fi"]})
        self.assertContains(response, "The Dark Knight")
        self.assertContains(response, "Inception")

        response = self.client.get("/movies/")
        self.assertContains(response, "The Dark Knight")
        self.assertContains(response, "Inception")

    def test_movie_and_actor_pagination_shows_six_items(self):
        for index in range(7):
            Movie.objects.create(
                title=f"Extra Film {index}", description="Pagination sample", release_year=2000 + index,
                category="Drama", age_rating="PG",
            )
        for index in range(5):
            Actor.objects.create(name=f"Extra Actor {index}")

        movie_first = self.client.get("/movies/")
        movie_second = self.client.get("/movies/?page=2")
        actor_first = self.client.get("/actors/")
        actor_second = self.client.get("/actors/?page=2")
        self.assertEqual(len(movie_first.context["movies"]), 6)
        self.assertEqual(len(movie_second.context["movies"]), 3)
        self.assertEqual(len(actor_first.context["actors"]), 6)
        self.assertEqual(len(actor_second.context["actors"]), 1)
        self.assertContains(movie_first, "Next")
        self.assertContains(actor_first, "Next")

    def test_add_movie_and_actor_feedback(self):
        movie_response = self.client.post("/movies/add/", {
            "title": "New Sample Film", "description": "A new sample.", "release_year": 2024,
            "category": "Drama", "age_rating": "PG", "poster_url": "", "cast": [],
        }, follow=True)
        self.assertContains(movie_response, "New Sample Film was added successfully.")

        actor_response = self.client.post("/actors/add/", {
            "name": "New Sample Actor", "bio": "A sample actor.", "avatar_url": "",
        }, follow=True)
        self.assertContains(actor_response, "New Sample Actor was added successfully.")

    def test_actor_search(self):
        response = self.client.get("/actors/", {"q": "Test"})
        self.assertContains(response, "Test Actor")
        self.assertNotContains(response, "Remove Actor")

    def test_review_submission_and_display(self):
        response = self.client.post(
            f"/reviews/{self.movie.pk}/add/", {"score": 5, "text": "A great film."}, follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your review was submitted successfully.")
        self.assertContains(response, "A great film.")
        self.assertContains(response, "viewer score")
        self.assertEqual(Review.objects.filter(movie=self.movie).count(), 1)
        self.assertContains(self.client.get("/"), "5.0/5 average")
        self.assertContains(self.client.get("/reviews/"), "A great film.")

    def test_add_two_gallery_photos_and_remove_one(self):
        for name in ("scene-one.png", "scene-two.png"):
            response = self.client.post(
                f"/movies/{self.movie.pk}/gallery/add/",
                {"caption": name, "image": self.image_upload(name)},
            )
            self.assertEqual(response.status_code, 302)
        self.assertEqual(MovieImage.objects.filter(movie=self.movie).count(), 2)
        self.assertContains(self.client.get(f"/movies/{self.movie.pk}/edit/"), "Gallery photo was added successfully.")
        first = MovieImage.objects.filter(movie=self.movie).first()
        response = self.client.post(f"/movies/{self.movie.pk}/gallery/{first.pk}/delete/", follow=True)
        self.assertContains(response, "Gallery photo was deleted successfully.")
        self.assertEqual(MovieImage.objects.filter(movie=self.movie).count(), 1)

    def test_add_gallery_photo_from_url(self):
        photo_url = "https://example.com/movie-still.jpg"
        response = self.client.post(
            f"/movies/{self.movie.pk}/gallery/add/",
            {"caption": "External still", "external_url": photo_url},
            follow=True,
        )
        self.assertContains(response, "External still")
        self.assertContains(response, photo_url)
        photo = MovieImage.objects.get(movie=self.movie, caption="External still")
        self.assertFalse(photo.image)
        self.assertEqual(photo.external_url, photo_url)

    def test_edit_and_delete_movie_and_actor(self):
        response = self.client.post(f"/movies/{self.movie.pk}/edit/", {
            "title": "The Dark Knight Updated", "description": "Updated description",
            "release_year": 2008, "category": "Crime", "age_rating": "PG-13",
            "cast": [self.actor.pk],
        })
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(f"/{self.movie.pk}/"), "The Dark Knight Updated was updated successfully.")
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.title, "The Dark Knight Updated")

        response = self.client.post(f"/actors/{self.actor.pk}/edit/", {
            "name": "Test Actor Updated", "bio": "Updated bio", "avatar_url": "",
        })
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(f"/actors/{self.actor.pk}/"), "Test Actor Updated was updated successfully.")
        self.actor.refresh_from_db()
        self.assertEqual(self.actor.name, "Test Actor Updated")

        self.assertEqual(self.client.get(f"/movies/{self.second_movie.pk}/delete/").status_code, 200)
        response = self.client.post(f"/movies/{self.second_movie.pk}/delete/", follow=True)
        self.assertContains(response, "Inception was deleted successfully.")
        self.assertFalse(Movie.objects.filter(pk=self.second_movie.pk).exists())

        self.assertEqual(self.client.get(f"/actors/{self.other_actor.pk}/delete/").status_code, 200)
        response = self.client.post(f"/actors/{self.other_actor.pk}/delete/", follow=True)
        self.assertContains(response, "Remove Actor was deleted successfully.")
        self.assertFalse(Actor.objects.filter(pk=self.other_actor.pk).exists())


class SeedMoviesCommandTests(TestCase):
    def test_seed_populates_eight_films_and_all_posters(self):
        from django.core.management import call_command

        call_command("seed_movies", verbosity=0)
        self.assertEqual(Movie.objects.count(), 8)
        self.assertEqual(Actor.objects.count(), 40)
        self.assertEqual(Actor.objects.exclude(avatar="").count(), 30)
        self.assertEqual(Movie.objects.exclude(featured_image="").count(), 6)
        self.assertEqual(Movie.objects.exclude(poster_url="").count(), 8)
        self.assertEqual(MovieImage.objects.count(), 48)
        self.assertTrue(all(movie.gallery.count() == 6 for movie in Movie.objects.all()))
        self.assertEqual(MovieImage.objects.filter(external_url__gt="").count(), 12)
        self.assertEqual(Movie.objects.get(title="The Matrix").cast.count(), 5)
        self.assertEqual(Movie.objects.get(title="The Godfather").cast.count(), 5)
        movie = Movie.objects.get(title="Inception")
        detail = self.client.get(f"/{movie.pk}/")
        self.assertContains(detail, "data-gallery-next")
        self.assertContains(detail, "data-gallery-previous")
        self.assertEqual(detail.content.decode().count('data-gallery-index="'), 6)
        self.assertContains(detail, "Photo gallery")

