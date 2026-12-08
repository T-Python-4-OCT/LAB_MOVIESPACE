from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AdminAccessTests(TestCase):
    def test_admin_login_and_catalogue_forms(self):
        index = reverse('admin:index')
        login = reverse('admin:login')
        self.assertRedirects(self.client.get(index), f'{login}?next={index}')
        user = get_user_model().objects.create_superuser('test-editor', password='test-only')
        response = self.client.post(login, {'username': user.username, 'password': 'test-only', 'next': index}, follow=True)
        self.assertContains(response, 'Site administration')
        for model in ('movies_movie', 'actors_actor', 'movies_review', 'movies_movieimage'):
            with self.subTest(model=model):
                self.assertContains(response, reverse(f'admin:{model}_changelist'))
                self.assertEqual(self.client.get(reverse(f'admin:{model}_changelist')).status_code, 200)
                self.assertEqual(self.client.get(reverse(f'admin:{model}_add')).status_code, 200)

    def test_review_moderator_can_only_remove_flagged_reviews(self):
        from django.contrib.auth.models import Permission
        from movies.models import Movie, Review

        moderator = get_user_model().objects.create_user('test-moderator', is_staff=True)
        moderator.user_permissions.set(Permission.objects.filter(
            content_type__app_label='movies', codename__in=['view_review', 'delete_review']
        ))
        movie = Movie.objects.create(title='Example', release_year=2024)
        normal = Review.objects.create(movie=movie, text='Ordinary review', score=3)
        flagged = Review.objects.create(movie=movie, text='Moderation example', score=2, is_abusive=True)
        self.client.force_login(moderator)
        listing = reverse('admin:movies_review_changelist')
        self.assertContains(self.client.get(listing), flagged.text)
        self.assertNotContains(self.client.get(listing), normal.text)
        self.assertEqual(self.client.post(reverse('admin:movies_review_add'), {}).status_code, 403)
        self.client.post(reverse('admin:movies_review_change', args=[normal.pk]), {'is_abusive': 'on'})
        normal.refresh_from_db()
        self.assertFalse(normal.is_abusive)
        self.client.post(reverse('admin:movies_review_delete', args=[normal.pk]), {'post': 'yes'})
        self.client.post(listing, {'action': 'delete_selected', '_selected_action': [normal.pk], 'post': 'yes'})
        self.assertTrue(Review.objects.filter(pk=normal.pk).exists())
        for model in ('movies_movie', 'movies_movieimage', 'actors_actor', 'auth_user', 'auth_group'):
            self.assertEqual(self.client.get(reverse(f'admin:{model}_changelist')).status_code, 403)
        self.assertEqual(self.client.post(reverse('admin:movies_review_delete', args=[flagged.pk]),
                                          {'post': 'yes'}).status_code, 302)
        self.assertFalse(Review.objects.filter(pk=flagged.pk).exists())
