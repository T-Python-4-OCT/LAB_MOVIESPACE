import io
import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from actors.models import Actor
from .models import Movie, MovieImage, Review

TEMP_MEDIA = tempfile.mkdtemp()


def make_image(name='test.jpg'):
    """Create a small in-memory JPEG for upload tests."""
    buffer = io.BytesIO()
    Image.new('RGB', (40, 60), 'red').save(buffer, 'JPEG')
    return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/jpeg')


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class MovieTestCase(TestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.actor = Actor.objects.create(name='Tom Hardy', bio='Actor', avatar=make_image())
        self.night = Movie.objects.create(
            title='A Nightmare on Elm Street', description='Horror', release_year=1984,
            category='Horror', age_rating='16+', featured_image=make_image())
        self.house = Movie.objects.create(
            title='The Night House', description='Horror', release_year=2021,
            category='Horror', age_rating='18+', featured_image=make_image())
        self.comedy = Movie.objects.create(
            title='Night at the Museum', description='Comedy', release_year=2006,
            category='Comedy', age_rating='PG', featured_image=make_image())
        self.night.cast.add(self.actor)

    def titles(self, url):
        return {movie.title for movie in self.client.get(url).context['movies']}


class MovieListTests(MovieTestCase):

    def test_search_is_partial_and_case_insensitive(self):
        self.assertEqual(len(self.titles('/movies/?q=NIGHT')), 3)

    def test_filters_work_alone(self):
        self.assertEqual(self.titles('/movies/?category=Comedy'), {'Night at the Museum'})
        self.assertEqual(self.titles('/movies/?age_rating=18%2B'), {'The Night House'})

    def test_search_with_both_filters(self):
        url = '/movies/?q=night&category=Horror&age_rating=16%2B'
        self.assertEqual(self.titles(url), {'A Nightmare on Elm Street'})

    def test_selected_values_stay_visible(self):
        response = self.client.get('/movies/?q=night&category=Horror&age_rating=16%2B')
        self.assertContains(response, 'value="night"')
        self.assertContains(response, 'value="Horror" selected')
        self.assertContains(response, 'value="16+" selected')

    def test_no_results_message(self):
        response = self.client.get('/movies/?category=Animation')
        self.assertContains(response, 'No movies match your search')


class MovieDetailTests(MovieTestCase):

    def test_detail_shows_info_and_cast_link(self):
        response = self.client.get(reverse('movies:movie_detail', args=[self.night.id]))
        self.assertContains(response, 'A Nightmare on Elm Street')
        self.assertContains(response, reverse('actors:actor_detail', args=[self.actor.id]))

    def test_post_review(self):
        url = reverse('movies:movie_detail', args=[self.night.id])
        response = self.client.post(url, {'score': 4, 'text': 'Scary!'}, follow=True)
        self.assertEqual(self.night.reviews.count(), 1)
        self.assertContains(response, 'Scary!')

    def test_invalid_review_shows_errors(self):
        url = reverse('movies:movie_detail', args=[self.night.id])
        response = self.client.post(url, {'score': 9, 'text': ''})
        self.assertEqual(self.night.reviews.count(), 0)
        self.assertContains(response, 'errorlist')


class MovieManageTests(MovieTestCase):

    def test_create_movie_with_cast(self):
        data = {'title': 'New Movie', 'description': 'd', 'release_year': 2020, 'category': 'Drama',
                'age_rating': 'PG', 'cast': [self.actor.id], 'featured_image': make_image()}
        self.client.post(reverse('movies:movie_create'), data)
        movie = Movie.objects.get(title='New Movie')
        self.assertEqual(list(movie.cast.all()), [self.actor])

    def test_future_year_is_rejected(self):
        data = {'title': 'Future', 'description': 'd', 'release_year': 2999, 'category': 'Drama',
                'age_rating': 'PG', 'featured_image': make_image()}
        response = self.client.post(reverse('movies:movie_create'), data)
        self.assertContains(response, 'Enter a year between')
        self.assertFalse(Movie.objects.filter(title='Future').exists())

    def test_edit_movie(self):
        data = {'title': 'Edited', 'description': 'd', 'release_year': 1984,
                'category': 'Horror', 'age_rating': '16+', 'cast': []}
        self.client.post(reverse('movies:movie_update', args=[self.night.id]), data)
        self.night.refresh_from_db()
        self.assertEqual(self.night.title, 'Edited')
        self.assertEqual(self.night.cast.count(), 0)

    def test_delete_page_names_movie(self):
        response = self.client.get(reverse('movies:movie_delete', args=[self.night.id]))
        self.assertContains(response, 'A Nightmare on Elm Street')
        self.assertContains(response, 'Cancel')

    def test_delete_removes_reviews_and_gallery(self):
        Review.objects.create(movie=self.night, score=5, text='x')
        MovieImage.objects.create(movie=self.night, image=make_image())
        self.client.post(reverse('movies:movie_delete', args=[self.night.id]))
        self.assertFalse(Movie.objects.filter(id=self.night.id).exists())
        self.assertEqual(Review.objects.count(), 0)
        self.assertEqual(MovieImage.objects.count(), 0)
        self.assertTrue(Actor.objects.filter(id=self.actor.id).exists())

    def test_gallery_add_and_remove(self):
        add_url = reverse('movies:gallery_add', args=[self.night.id])
        self.client.post(add_url, {'image': make_image('one.jpg')})
        self.client.post(add_url, {'image': make_image('two.jpg')})
        self.assertEqual(self.night.images.count(), 2)

        image = self.night.images.first()
        self.client.post(reverse('movies:gallery_delete', args=[image.id]))
        self.assertEqual(self.night.images.count(), 1)
