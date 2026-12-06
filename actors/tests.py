import io
import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from movies.models import Movie
from .models import Actor

TEMP_MEDIA = tempfile.mkdtemp()


def make_image(name='test.jpg'):
    """Create a small in-memory JPEG for upload tests."""
    buffer = io.BytesIO()
    Image.new('RGB', (40, 40), 'blue').save(buffer, 'JPEG')
    return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/jpeg')


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ActorTests(TestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.actor = Actor.objects.create(name='Tom Hardy', bio='English actor', avatar=make_image())
        self.movie = Movie.objects.create(
            title='Inception', description='Dreams', release_year=2010,
            category='Sci-Fi', age_rating='PG-13', featured_image=make_image())
        self.movie.cast.add(self.actor)

    def test_search_is_partial_and_case_insensitive(self):
        response = self.client.get('/actors/?q=HARD')
        self.assertEqual([actor.name for actor in response.context['actors']], ['Tom Hardy'])

    def test_no_results_message(self):
        self.assertContains(self.client.get('/actors/?q=zzz'), 'No actors found')

    def test_detail_links_to_movies(self):
        response = self.client.get(reverse('actors:actor_detail', args=[self.actor.id]))
        self.assertContains(response, 'English actor')
        self.assertContains(response, reverse('movies:movie_detail', args=[self.movie.id]))

    def test_create_actor(self):
        data = {'name': 'Emma Stone', 'bio': 'Actress', 'avatar': make_image()}
        self.client.post(reverse('actors:actor_create'), data)
        self.assertTrue(Actor.objects.filter(name='Emma Stone').exists())

    def test_edit_actor_and_replace_avatar(self):
        data = {'name': 'Tom Hardy', 'bio': 'Updated bio', 'avatar': make_image('new.jpg')}
        self.client.post(reverse('actors:actor_update', args=[self.actor.id]), data)
        self.actor.refresh_from_db()
        self.assertEqual(self.actor.bio, 'Updated bio')
        self.assertIn('new', self.actor.avatar.name)

    def test_delete_actor_keeps_movie(self):
        response = self.client.get(reverse('actors:actor_delete', args=[self.actor.id]))
        self.assertContains(response, 'Tom Hardy')

        self.client.post(reverse('actors:actor_delete', args=[self.actor.id]))
        self.assertFalse(Actor.objects.filter(id=self.actor.id).exists())
        self.assertTrue(Movie.objects.filter(id=self.movie.id).exists())
        self.assertEqual(self.movie.cast.count(), 0)
