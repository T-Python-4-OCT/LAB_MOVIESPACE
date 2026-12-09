from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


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
