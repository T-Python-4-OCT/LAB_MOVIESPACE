import io
import shutil
import tempfile

from django.contrib.auth.models import User
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from movies.models import Movie
from .models import Actor
from .views import ACTORS_PER_PAGE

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

    def test_pagination(self):
        for number in range(5):
            Actor.objects.create(name=f'Actor {number}', bio='b', avatar=make_image())
        first = self.client.get('/actors/').context['page_obj']
        self.assertEqual(len(first), ACTORS_PER_PAGE)
        self.assertEqual(first.paginator.count, 6)
        second = self.client.get('/actors/?page=2').context['page_obj']
        self.assertEqual(len(second), 6 - ACTORS_PER_PAGE)

    def test_search_is_kept_in_page_links(self):
        for number in range(5):
            Actor.objects.create(name=f'Tom Extra {number}', bio='b', avatar=make_image())
        self.assertContains(self.client.get('/actors/?q=tom'), 'href="?q=tom&amp;page=2"')

    def test_actor_page_cards_show_average_rating(self):
        self.movie.reviews.create(score=4, text='good')
        response = self.client.get(reverse('actors:actor_detail', args=[self.actor.id]))
        self.assertContains(response, '★ 4.0')

    def login_admin(self):
        self.client.force_login(User.objects.create_user('boss', password='Secret!234', is_staff=True))

    def test_messages(self):
        self.login_admin()
        response = self.client.post(reverse('actors:actor_delete', args=[self.actor.id]))
        self.assertIn('Tom Hardy was deleted.', [str(m) for m in get_messages(response.wsgi_request)])

    def test_no_results_message(self):
        self.assertContains(self.client.get('/actors/?q=zzz'), 'No actors found')

    def test_detail_links_to_movies(self):
        response = self.client.get(reverse('actors:actor_detail', args=[self.actor.id]))
        self.assertContains(response, 'English actor')
        self.assertContains(response, reverse('movies:movie_detail', args=[self.movie.id]))

    def test_create_actor(self):
        self.login_admin()
        data = {'name': 'Emma Stone', 'bio': 'Actress', 'avatar': make_image()}
        self.client.post(reverse('actors:actor_create'), data)
        self.assertTrue(Actor.objects.filter(name='Emma Stone').exists())

    def test_edit_actor_and_replace_avatar(self):
        self.login_admin()
        data = {'name': 'Tom Hardy', 'bio': 'Updated bio', 'avatar': make_image('new.jpg')}
        self.client.post(reverse('actors:actor_update', args=[self.actor.id]), data)
        self.actor.refresh_from_db()
        self.assertEqual(self.actor.bio, 'Updated bio')
        self.assertIn('new', self.actor.avatar.name)

    def test_delete_actor_keeps_movie(self):
        self.login_admin()
        response = self.client.get(reverse('actors:actor_delete', args=[self.actor.id]))
        self.assertContains(response, 'Tom Hardy')

        self.client.post(reverse('actors:actor_delete', args=[self.actor.id]))
        self.assertFalse(Actor.objects.filter(id=self.actor.id).exists())
        self.assertTrue(Movie.objects.filter(id=self.movie.id).exists())
        self.assertEqual(self.movie.cast.count(), 0)


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ActorAdminOnlyTests(TestCase):
    """Adding, editing and deleting actors is for admins only (same rule as movies)."""

    def setUp(self):
        self.actor = Actor.objects.create(name='Tom Hardy', bio='b', avatar=make_image())
        self.urls = [
            reverse('actors:actor_create'),
            reverse('actors:actor_update', args=[self.actor.id]),
            reverse('actors:actor_delete', args=[self.actor.id]),
        ]

    def test_visitor_is_sent_to_login(self):
        for url in self.urls:
            response = self.client.get(url)
            self.assertRedirects(response, f"{reverse('accounts:login')}?next={url}", fetch_redirect_response=False)

    def test_regular_user_is_refused(self):
        self.client.force_login(User.objects.create_user('sara', password='Secret!234'))
        for url in self.urls:
            self.assertRedirects(self.client.get(url), reverse('actors:actor_list'), fetch_redirect_response=False)

    def test_visitor_cannot_delete_with_post(self):
        self.client.post(reverse('actors:actor_delete', args=[self.actor.id]))
        self.assertTrue(Actor.objects.filter(id=self.actor.id).exists())

    def test_buttons_only_for_admin(self):
        detail = reverse('actors:actor_detail', args=[self.actor.id])
        self.assertNotContains(self.client.get('/actors/'), '+ Add Actor')
        self.assertNotContains(self.client.get(detail), 'Delete actor')

        self.client.force_login(User.objects.create_user('boss', password='Secret!234', is_staff=True))
        self.assertContains(self.client.get('/actors/'), '+ Add Actor')
        self.assertContains(self.client.get(detail), 'Delete actor')
