import io
import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from actors.models import Actor
from movies.models import Movie, Review

TEMP_MEDIA = tempfile.mkdtemp()


def make_image():
    buffer = io.BytesIO()
    Image.new('RGB', (40, 60), 'green').save(buffer, 'JPEG')
    return SimpleUploadedFile('test.jpg', buffer.getvalue(), content_type='image/jpeg')


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class HomePageTests(TestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.good = Movie.objects.create(
            title='Good Movie', description='d', release_year=2010,
            category='Drama', age_rating='PG', featured_image=make_image())
        self.great = Movie.objects.create(
            title='Great Movie', description='d', release_year=2012,
            category='Drama', age_rating='PG', featured_image=make_image())
        Review.objects.create(movie=self.good, score=3, text='Old review')
        Review.objects.create(movie=self.great, score=5, text='New review')

        self.busy = Actor.objects.create(name='Busy Actor', bio='b', avatar=make_image())
        self.new = Actor.objects.create(name='New Actor', bio='b', avatar=make_image())
        self.good.cast.add(self.busy)
        self.great.cast.add(self.busy, self.new)

    def test_home_page_sections(self):
        response = self.client.get('/')
        self.assertContains(response, 'Top Rated Movies')
        self.assertContains(response, 'Top Actors')
        self.assertContains(response, 'Latest Reviews')

    def test_top_movies_ordered_by_average_score(self):
        top_movies = list(self.client.get('/').context['top_movies'])
        self.assertEqual(top_movies[0], self.great)

    def test_top_actors_ordered_by_movie_count(self):
        top_actors = list(self.client.get('/').context['top_actors'])
        self.assertEqual(top_actors[0], self.busy)
        self.assertEqual(top_actors[0].movie_count, 2)

    def test_latest_reviews_newest_first(self):
        latest = list(self.client.get('/').context['latest_reviews'])
        self.assertEqual(latest[0].text, 'New review')
