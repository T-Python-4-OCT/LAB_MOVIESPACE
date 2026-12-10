import shutil
import tempfile

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from movies.models import Movie, Review
from movies.tests import make_image
from .models import Profile

TEMP_MEDIA = tempfile.mkdtemp()


class SignUpTests(TestCase):

    def test_sign_up_creates_user_and_logs_in(self):
        data = {'username': 'sara', 'password1': 'Popcorn!2026', 'password2': 'Popcorn!2026'}
        response = self.client.post(reverse('accounts:signup'), data, follow=True)
        self.assertTrue(User.objects.filter(username='sara').exists())
        self.assertTrue(response.context['user'].is_authenticated)
        self.assertContains(response, 'Welcome to MovieSpace, sara!')

    def test_new_users_are_not_admins(self):
        data = {'username': 'sara', 'password1': 'Popcorn!2026', 'password2': 'Popcorn!2026'}
        self.client.post(reverse('accounts:signup'), data)
        self.assertFalse(User.objects.get(username='sara').is_staff)

    def test_returns_to_the_page_in_next(self):
        data = {'username': 'sara', 'password1': 'Popcorn!2026', 'password2': 'Popcorn!2026', 'next': '/movies/'}
        response = self.client.post(reverse('accounts:signup'), data)
        self.assertRedirects(response, '/movies/', fetch_redirect_response=False)

    def test_ignores_next_to_another_site(self):
        data = {'username': 'sara', 'password1': 'Popcorn!2026', 'password2': 'Popcorn!2026',
                'next': 'https://evil.example.com/'}
        response = self.client.post(reverse('accounts:signup'), data)
        self.assertRedirects(response, reverse('main:home'), fetch_redirect_response=False)

    def test_passwords_must_match(self):
        data = {'username': 'sara', 'password1': 'Popcorn!2026', 'password2': 'Different!2026'}
        response = self.client.post(reverse('accounts:signup'), data)
        self.assertFalse(User.objects.filter(username='sara').exists())
        self.assertContains(response, 'errorlist')


class LoginLogoutTests(TestCase):

    def setUp(self):
        User.objects.create_user('sara', password='Popcorn!2026')

    def test_login(self):
        data = {'username': 'sara', 'password': 'Popcorn!2026'}
        response = self.client.post(reverse('accounts:login'), data, follow=True)
        self.assertTrue(response.context['user'].is_authenticated)
        self.assertContains(response, 'Welcome back, sara.')

    def test_wrong_password(self):
        response = self.client.post(reverse('accounts:login'), {'username': 'sara', 'password': 'wrong'})
        self.assertFalse(response.context['user'].is_authenticated)
        self.assertContains(response, 'Wrong username or password')

    def test_logout_needs_post(self):
        self.client.login(username='sara', password='Popcorn!2026')
        self.client.get(reverse('accounts:logout'))
        self.assertIn('_auth_user_id', self.client.session)

        response = self.client.post(reverse('accounts:logout'), follow=True)
        self.assertFalse(response.context['user'].is_authenticated)
        self.assertContains(response, 'You have logged out.')

    def test_navbar_shows_account_links(self):
        self.assertContains(self.client.get('/'), 'Sign up')
        self.client.login(username='sara', password='Popcorn!2026')
        response = self.client.get('/')
        self.assertContains(response, 'Log out')
        self.assertNotContains(response, '>Admin<')


# ---------- Profile (OneToOne) ----------


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ProfileTests(TestCase):

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.sara = User.objects.create_user('sara', password='Popcorn!2026')
        self.omar = User.objects.create_user('omar', password='Popcorn!2026')
        self.movie = Movie.objects.create(
            title='Inception', description='Dreams', release_year=2010,
            category='Sci-Fi', age_rating='PG-13', featured_image=make_image())

    def test_sign_up_creates_a_profile(self):
        data = {'username': 'lina', 'password1': 'Popcorn!2026', 'password2': 'Popcorn!2026'}
        self.client.post(reverse('accounts:signup'), data)
        self.assertTrue(Profile.objects.filter(user__username='lina').exists())

    def test_one_user_one_profile(self):
        Profile.objects.create(user=self.sara)
        self.assertEqual(self.sara.profile.user, self.sara)
        with self.assertRaises(Exception):
            Profile.objects.create(user=self.sara)  # OneToOne: a second profile is refused

    def test_deleting_user_deletes_profile(self):
        Profile.objects.create(user=self.sara)
        self.sara.delete()
        self.assertFalse(Profile.objects.exists())

    def test_profile_page_shows_bio_favorite_and_reviews(self):
        Profile.objects.create(user=self.sara, bio='I love sci-fi.', favorite_movie=self.movie)
        Review.objects.create(movie=self.movie, user=self.sara, score=5, text='Mind-bending')
        response = self.client.get(reverse('accounts:profile', args=['sara']))
        self.assertContains(response, 'I love sci-fi.')
        self.assertContains(response, 'Favorite movie')
        self.assertContains(response, 'Mind-bending')
        self.assertContains(response, '1 review')

    def test_profile_is_created_for_old_users(self):
        # sara has no profile yet (made with create_user, like createsuperuser)
        response = self.client.get(reverse('accounts:profile', args=['sara']))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Profile.objects.filter(user=self.sara).exists())

    def test_unknown_user_is_404(self):
        response = self.client.get(reverse('accounts:profile', args=['nobody']))
        self.assertEqual(response.status_code, 404)

    def test_edit_button_only_for_owner(self):
        self.client.force_login(self.sara)
        self.assertContains(self.client.get(reverse('accounts:profile', args=['sara'])), 'Edit profile')
        self.assertNotContains(self.client.get(reverse('accounts:profile', args=['omar'])), 'Edit profile')

    def test_edit_needs_login(self):
        response = self.client.get(reverse('accounts:profile_edit'))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={reverse('accounts:profile_edit')}")

    def test_edit_saves_own_profile_with_picture(self):
        self.client.force_login(self.sara)
        data = {'bio': 'New bio', 'favorite_movie': self.movie.id, 'avatar': make_image('me.jpg')}
        response = self.client.post(reverse('accounts:profile_edit'), data)
        self.assertRedirects(response, reverse('accounts:profile', args=['sara']))
        profile = Profile.objects.get(user=self.sara)
        self.assertEqual(profile.bio, 'New bio')
        self.assertEqual(profile.favorite_movie, self.movie)
        self.assertTrue(profile.avatar.name.startswith('profiles/'))
        self.assertFalse(Profile.objects.filter(user=self.omar, bio='New bio').exists())

    def test_bio_is_limited_to_300_characters(self):
        self.client.force_login(self.sara)
        response = self.client.post(reverse('accounts:profile_edit'), {'bio': 'x' * 301})
        self.assertContains(response, 'errorlist')

    def test_deleting_favorite_movie_keeps_profile(self):
        Profile.objects.create(user=self.sara, favorite_movie=self.movie)
        self.movie.delete()
        self.assertIsNone(Profile.objects.get(user=self.sara).favorite_movie)

    def test_review_author_links_to_profile(self):
        Review.objects.create(movie=self.movie, user=self.omar, score=4, text='Good')
        response = self.client.get(reverse('movies:movie_detail', args=[self.movie.id]))
        self.assertContains(response, f'href="{reverse("accounts:profile", args=["omar"])}"')
