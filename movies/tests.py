import io
import shutil
import tempfile

from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from actors.models import Actor
from .models import Movie, MovieImage, Review
from .views import MOVIES_PER_PAGE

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


class MovieListLab2Tests(MovieTestCase):
    """Pagination, several categories at once, and ratings on cards."""

    def add_movies(self, count, category='Drama'):
        for number in range(count):
            Movie.objects.create(title=f'Extra {number}', description='d', release_year=2000 + number,
                                 category=category, age_rating='PG', featured_image=make_image())

    def test_pagination_shows_a_fixed_number_per_page(self):
        self.add_movies(5)  # 3 + 5 = 8 movies
        first = self.client.get('/movies/').context['page_obj']
        self.assertEqual(len(first), MOVIES_PER_PAGE)
        self.assertEqual(first.paginator.count, 8)

        last = self.client.get(f'/movies/?page={first.paginator.num_pages}').context['page_obj']
        self.assertEqual(len(last), 8 - MOVIES_PER_PAGE * (first.paginator.num_pages - 1))
        self.assertFalse(last.has_next())

    def test_page_links_keep_the_filters(self):
        self.add_movies(5, category='Horror')
        response = self.client.get('/movies/?category=Horror')
        self.assertContains(response, 'href="?category=Horror&amp;page=2"')

    def test_filter_by_several_categories(self):
        Movie.objects.create(title='Fast Action', description='d', release_year=2019,
                             category='Action', age_rating='PG-13', featured_image=make_image())
        titles = self.titles('/movies/?category=Horror&category=Action')
        self.assertEqual(titles, {'A Nightmare on Elm Street', 'The Night House', 'Fast Action'})

    def test_several_categories_with_search_and_age(self):
        url = '/movies/?q=night&category=Horror&category=Comedy&age_rating=PG'
        self.assertEqual(self.titles(url), {'Night at the Museum'})

    def test_selected_categories_stay_selected(self):
        response = self.client.get('/movies/?category=Horror&category=Comedy')
        self.assertContains(response, 'value="Horror" selected')
        self.assertContains(response, 'value="Comedy" selected')
        self.assertNotContains(response, 'value="Action" selected')

    def test_cards_show_average_rating(self):
        Review.objects.create(movie=self.night, score=5, text='a')
        Review.objects.create(movie=self.night, score=4, text='b')
        response = self.client.get('/movies/?q=nightmare')
        self.assertContains(response, '★ 4.5')

    def test_cards_without_reviews_say_so(self):
        response = self.client.get('/movies/?q=museum')
        self.assertContains(response, 'title="No reviews yet"')


class MovieDetailTests(MovieTestCase):

    def test_detail_shows_info_and_cast_link(self):
        response = self.client.get(reverse('movies:movie_detail', args=[self.night.id]))
        self.assertContains(response, 'A Nightmare on Elm Street')
        self.assertContains(response, reverse('actors:actor_detail', args=[self.actor.id]))

    def test_detail_shows_average_rating(self):
        Review.objects.create(movie=self.night, score=5, text='a')
        Review.objects.create(movie=self.night, score=2, text='b')
        response = self.client.get(reverse('movies:movie_detail', args=[self.night.id]))
        self.assertContains(response, '★ 3.5 / 5')
        self.assertContains(response, 'from 2 reviews')

    def test_detail_without_reviews(self):
        response = self.client.get(reverse('movies:movie_detail', args=[self.house.id]))
        self.assertContains(response, 'No reviews yet')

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


class MovieMessageTests(MovieTestCase):
    """Feedback messages after adding, updating, deleting and on errors."""

    def messages_after(self, response):
        return [(m.level_tag, str(m)) for m in get_messages(response.wsgi_request)]

    def test_message_after_adding(self):
        data = {'title': 'Brand New', 'description': 'd', 'release_year': 2020, 'category': 'Drama',
                'age_rating': 'PG', 'featured_image': make_image()}
        response = self.client.post(reverse('movies:movie_create'), data)
        self.assertIn(('success', '"Brand New" was added.'), self.messages_after(response))

    def test_message_after_updating(self):
        data = {'title': 'Renamed', 'description': 'd', 'release_year': 1984,
                'category': 'Horror', 'age_rating': '16+'}
        response = self.client.post(reverse('movies:movie_update', args=[self.night.id]), data)
        self.assertIn(('success', '"Renamed" was updated.'), self.messages_after(response))

    def test_message_after_deleting(self):
        response = self.client.post(reverse('movies:movie_delete', args=[self.house.id]))
        self.assertIn(('success', '"The Night House" was deleted.'), self.messages_after(response))

    def test_error_message_when_form_is_invalid(self):
        response = self.client.post(reverse('movies:movie_create'), {'title': ''})
        self.assertEqual(self.messages_after(response)[0][0], 'error')

    def test_messages_are_shown_on_the_next_page(self):
        response = self.client.post(reverse('movies:movie_delete', args=[self.house.id]), follow=True)
        self.assertContains(response, 'class="toast toast-success"')
        self.assertContains(response, '&quot;The Night House&quot; was deleted.')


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
