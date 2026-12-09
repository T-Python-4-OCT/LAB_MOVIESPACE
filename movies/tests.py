from django.urls import reverse

from core.testutils import MediaTestCase, image_file

from .models import Movie, MovieImage


class MovieListTests(MediaTestCase):
    def setUp(self):
        self.make_movie("Night Hollow", Movie.Category.HORROR, Movie.AgeRating.AGE_16)
        self.make_movie("Night Train", Movie.Category.HORROR, Movie.AgeRating.AGE_18)
        self.make_movie("Good Night Moon", Movie.Category.COMEDY, Movie.AgeRating.AGE_16)
        self.make_movie("Orbit", Movie.Category.SCI_FI, Movie.AgeRating.PG)
        self.url = reverse("movies:movie_list")

    def titles(self, **params):
        return sorted(m.title for m in self.client.get(self.url, params).context["movies"])

    def test_search_is_partial_and_case_insensitive(self):                    # check 2
        self.assertEqual(self.titles(q="NIGHT"), ["Good Night Moon", "Night Hollow", "Night Train"])

    def test_category_filter(self):                                           # check 3
        self.assertEqual(self.titles(category="horror"), ["Night Hollow", "Night Train"])

    def test_age_rating_filter(self):                                         # check 4
        self.assertEqual(self.titles(age_rating="16+"), ["Good Night Moon", "Night Hollow"])

    def test_search_and_filters_together(self):                               # check 5
        self.assertEqual(self.titles(q="night", category="horror", age_rating="16+"), ["Night Hollow"])

    def test_filters_are_kept_in_the_form(self):
        res = self.client.get(self.url, {"q": "night", "category": "horror", "age_rating": "16+"})
        self.assertContains(res, 'value="night"')
        self.assertContains(res, 'name="category" value="horror" checked')
        self.assertContains(res, '<option value="16+" selected>')

    def test_reset_shows_everything(self):                                    # check 6
        res = self.client.get(self.url)
        self.assertEqual(len(res.context["movies"]), 4)
        self.assertFalse(res.context["is_filtered"])
        filtered = self.client.get(self.url, {"q": "night"})
        self.assertContains(filtered, f'href="{self.url}">Reset')

    def test_no_results_message(self):
        res = self.client.get(self.url, {"q": "zzz"})
        self.assertContains(res, "No movies match your filters")

    def test_unknown_filter_values_are_ignored(self):
        self.assertEqual(len(self.titles(category="western", age_rating="99")), 4)

    def test_filter_by_more_than_one_category(self):
        # ?category=horror&category=comedy -> horror OR comedy movies
        self.assertEqual(self.titles(category=["horror", "comedy"]), ["Good Night Moon", "Night Hollow", "Night Train"])
        res = self.client.get(self.url, {"category": ["horror", "sci-fi"]})
        self.assertContains(res, 'name="category" value="horror" checked')
        self.assertContains(res, 'name="category" value="sci-fi" checked')
        self.assertNotContains(res, 'name="category" value="comedy" checked')


class MovieListPaginationTests(MediaTestCase):
    def setUp(self):
        for i in range(1, 14):  # 13 movies -> pages of 6, 6, 1
            self.make_movie(f"Movie {i:02}", Movie.Category.DRAMA, Movie.AgeRating.PG)
        self.url = reverse("movies:movie_list")

    def test_six_movies_per_page(self):
        res = self.client.get(self.url, {"sort": "title"})
        self.assertEqual(len(res.context["movies"]), 6)
        self.assertEqual(res.context["page_obj"].paginator.num_pages, 3)
        self.assertContains(res, "Next")

    def test_next_pages(self):
        page2 = self.client.get(self.url, {"sort": "title", "page": 2})
        self.assertEqual([m.title for m in page2.context["movies"]][0], "Movie 07")
        page3 = self.client.get(self.url, {"sort": "title", "page": 3})
        self.assertEqual([m.title for m in page3.context["movies"]], ["Movie 13"])

    def test_bad_page_numbers_are_safe(self):
        self.assertEqual(self.client.get(self.url, {"page": "abc"}).context["page_obj"].number, 1)
        self.assertEqual(self.client.get(self.url, {"page": 99}).context["page_obj"].number, 3)

    def test_page_links_keep_the_filters(self):
        res = self.client.get(self.url, {"q": "movie", "category": ["drama", "horror"]})
        self.assertContains(res, "category=drama&amp;category=horror&amp;page=2")


class MovieCrudTests(MediaTestCase):
    def test_create_movie(self):                                              # check 8
        self.login_admin()
        ryan, lily = self.make_actor("Ryan Cole"), self.make_actor("Lily Monroe")
        director = self.make_director()
        res = self.client.post(reverse("movies:movie_create"), {
            "title": "  The   Valley ", "description": "A love story.", "release_year": 2025,
            "category": "romance", "age_rating": "PG", "director": director.pk,
            "cast": [ryan.pk, lily.pk], "featured_image": image_file(),
        })
        movie = Movie.objects.get()
        self.assertRedirects(res, reverse("movies:movie_edit", args=[movie.pk]))
        self.assertEqual(movie.title, "The Valley")
        self.assertEqual(set(movie.cast.all()), {ryan, lily})
        self.assertEqual(movie.director, director)
        self.assertTrue(movie.featured_image.name.startswith("movies/posters/"))

    def test_create_movie_validation(self):
        self.login_admin()
        res = self.client.post(reverse("movies:movie_create"), {"title": "", "release_year": "abc"})
        self.assertEqual(res.status_code, 200)
        for msg in ("Enter the movie title.", "The release year must be a number.", "Choose a category.",
                    "Choose an age rating.", "Upload a poster image for the movie."):
            self.assertContains(res, msg)
        res = self.client.post(reverse("movies:movie_create"), {
            "title": "X", "description": "d", "release_year": 1500, "category": "drama", "age_rating": "PG",
            "featured_image": image_file()})
        self.assertContains(res, "greater than or equal to 1888")
        self.assertEqual(Movie.objects.count(), 0)

    def test_edit_movie_and_cast(self):                                       # check 9
        self.login_admin()
        ryan, lily = self.make_actor("Ryan Cole"), self.make_actor("Lily Monroe")
        movie = self.make_movie(cast=[ryan])
        res = self.client.post(reverse("movies:movie_edit", args=[movie.pk]), {
            "title": "Beyond the Light: Director's Cut", "description": "Longer.", "release_year": 2025,
            "category": "drama", "age_rating": "16+", "cast": [lily.pk], "featured_image": image_file("new.png"),
        })
        self.assertRedirects(res, movie.get_absolute_url())
        movie.refresh_from_db()
        self.assertEqual(movie.title, "Beyond the Light: Director's Cut")
        self.assertEqual(list(movie.cast.all()), [lily])
        self.assertIn("new", movie.featured_image.name)

    def test_delete_needs_confirmation_and_post(self):                        # check 10
        self.login_admin()
        movie = self.make_movie()
        url = reverse("movies:movie_delete", args=[movie.pk])
        res = self.client.get(url)
        self.assertContains(res, "Delete this movie?")
        self.assertContains(res, movie.title)
        self.assertTrue(Movie.objects.filter(pk=movie.pk).exists())          # GET never deletes
        self.assertRedirects(self.client.post(url), reverse("movies:movie_list"))
        self.assertFalse(Movie.objects.filter(pk=movie.pk).exists())

    def test_gallery_upload_multiple_and_remove_one(self):                    # checks 19, 20
        self.login_admin()
        movie = self.make_movie()
        res = self.client.post(reverse("movies:gallery_upload", args=[movie.pk]),
                               {"images": [image_file("a.png"), image_file("b.png"), image_file("c.png")]})
        self.assertRedirects(res, reverse("movies:movie_edit", args=[movie.pk]))
        self.assertEqual(movie.images.count(), 3)
        first = movie.images.first()
        delete_url = reverse("movies:gallery_image_delete", args=[first.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 405)        # GET can't delete
        self.client.post(delete_url)
        self.assertEqual(movie.images.count(), 2)
        self.assertFalse(MovieImage.objects.filter(pk=first.pk).exists())

    def test_gallery_upload_rejects_non_images(self):
        self.login_admin()
        from django.core.files.uploadedfile import SimpleUploadedFile
        movie = self.make_movie()
        res = self.client.post(reverse("movies:gallery_upload", args=[movie.pk]),
                               {"images": [SimpleUploadedFile("notes.txt", b"hello", content_type="text/plain")]})
        self.assertEqual(res.status_code, 400)
        self.assertEqual(movie.images.count(), 0)

    def test_movie_to_actor_navigation(self):                                 # check 17
        ryan = self.make_actor()
        movie = self.make_movie(cast=[ryan])
        self.assertContains(self.client.get(movie.get_absolute_url()), ryan.get_absolute_url())

    def test_detail_shows_everything(self):
        self.login_admin()
        movie = self.make_movie()
        MovieImage.objects.create(movie=movie, image=image_file("g.png"))
        res = self.client.get(movie.get_absolute_url())
        for text in ("Beyond the Light", "2024", "Sci-Fi", "13+", "Photos", "Write a Review", "Add to Watchlist",
                     "Edit Movie", "Delete Movie", "No reviews yet"):
            self.assertContains(res, text)


class MovieSortTests(MediaTestCase):
    def test_sort_by_rating_title_and_year(self):
        from reviews.models import Review
        old = self.make_movie("Alpha", year=1990)
        new = self.make_movie("Zulu", year=2020)
        Review.objects.create(movie=old, score=5, text="great")
        url = reverse("movies:movie_list")
        titles = lambda sort: [m.title for m in self.client.get(url, {"sort": sort}).context["movies"]]
        self.assertEqual(titles("rating"), ["Alpha", "Zulu"])     # rated first
        self.assertEqual(titles("year"), ["Zulu", "Alpha"])       # newest first
        self.assertEqual(titles("title"), ["Alpha", "Zulu"])
        self.assertEqual(titles("nonsense"), ["Zulu", "Alpha"])   # unknown sort -> default
        self.assertContains(self.client.get(url, {"sort": "rating"}), '<option value="rating" selected>')
