import shutil
import tempfile

from django.contrib.auth.models import Group, User
from django.contrib.messages import get_messages
from django.test import TestCase, override_settings
from django.urls import reverse

from actors.models import Actor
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


# ---------- Groups & permissions: Editors and Moderators ----------

@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class GroupPermissionTests(TestCase):

    def setUp(self):
        self.movie = Movie.objects.create(
            title='Inception', description='Dreams', release_year=2010,
            category='Sci-Fi', age_rating='PG-13', featured_image=make_image())
        self.actor = Actor.objects.create(name='Tom Hardy', bio='Actor', avatar=make_image())
        self.author = User.objects.create_user('omar', password='Popcorn!2026')
        self.review = Review.objects.create(movie=self.movie, user=self.author, score=4, text='Good')

    def login_as(self, group_name):
        user = User.objects.create_user(f'{group_name.lower()}_user', password='Popcorn!2026')
        user.groups.add(Group.objects.get(name=group_name))
        self.client.force_login(user)
        return user

    def detail(self):
        return self.client.get(reverse('movies:movie_detail', args=[self.movie.id]))

    # The groups are created by a migration, with exactly these permissions
    def test_groups_have_the_right_permissions(self):
        editors = set(Group.objects.get(name='Editors').permissions.values_list('codename', flat=True))
        moderators = set(Group.objects.get(name='Moderators').permissions.values_list('codename', flat=True))
        self.assertEqual(editors, {f'{action}_{model}' for action in ('view', 'add', 'change', 'delete')
                                   for model in ('movie', 'actor')})
        self.assertEqual(moderators, {'view_review', 'delete_review'})

    # ----- Editors -----
    def test_editor_can_add_change_and_delete_movies(self):
        self.login_as('Editors')
        self.assertEqual(self.client.get(reverse('movies:movie_create')).status_code, 200)
        self.assertEqual(self.client.get(reverse('movies:movie_update', args=[self.movie.id])).status_code, 200)
        self.client.post(reverse('movies:movie_delete', args=[self.movie.id]))
        self.assertFalse(Movie.objects.exists())

    def test_editor_can_add_change_and_delete_actors(self):
        self.login_as('Editors')
        self.assertEqual(self.client.get(reverse('actors:actor_create')).status_code, 200)
        self.assertEqual(self.client.get(reverse('actors:actor_update', args=[self.actor.id])).status_code, 200)
        self.client.post(reverse('actors:actor_delete', args=[self.actor.id]))
        self.assertFalse(Actor.objects.exists())

    def test_editor_sees_movie_buttons_and_role(self):
        self.login_as('Editors')
        response = self.detail()
        self.assertContains(response, 'Edit movie')
        self.assertContains(response, 'Delete movie')
        self.assertContains(response, '<span class="nav-role">Editor</span>')

    def test_editor_cannot_delete_reviews(self):
        self.login_as('Editors')
        self.assertNotContains(self.detail(), 'review-delete')
        self.client.post(reverse('movies:review_delete', args=[self.review.id]))
        self.assertTrue(Review.objects.filter(id=self.review.id).exists())

    # ----- Moderators -----
    def test_moderator_can_delete_any_review(self):
        self.login_as('Moderators')
        self.assertContains(self.detail(), 'review-delete')
        self.client.post(reverse('movies:review_delete', args=[self.review.id]))
        self.assertFalse(Review.objects.filter(id=self.review.id).exists())

    def test_moderator_cannot_change_reviews(self):
        moderator = self.login_as('Moderators')
        self.assertTrue(moderator.has_perm('movies.delete_review'))
        self.assertFalse(moderator.has_perm('movies.change_review'))

    def test_moderator_cannot_manage_movies_or_actors(self):
        self.login_as('Moderators')
        response = self.client.get(reverse('movies:movie_create'))
        self.assertRedirects(response, reverse('movies:movie_list'))
        self.assertIn("You don't have permission to do that.", [str(m) for m in get_messages(response.wsgi_request)])
        self.client.post(reverse('actors:actor_delete', args=[self.actor.id]))
        self.assertTrue(Actor.objects.exists())
        response = self.detail()
        self.assertNotContains(response, 'Edit movie')
        self.assertContains(response, '<span class="nav-role">Moderator</span>')

    # ----- Everyone else stays as before -----
    def test_normal_user_cannot_delete_others_reviews_or_add_movies(self):
        self.client.force_login(User.objects.create_user('sara', password='Popcorn!2026'))
        self.client.post(reverse('movies:review_delete', args=[self.review.id]))
        self.assertTrue(Review.objects.filter(id=self.review.id).exists())
        self.assertRedirects(self.client.get(reverse('movies:movie_create')), reverse('movies:movie_list'))

    def test_staff_flag_alone_gives_no_permissions(self):
        self.client.force_login(User.objects.create_user('staff', password='Popcorn!2026', is_staff=True))
        self.assertRedirects(self.client.get(reverse('movies:movie_create')), reverse('movies:movie_list'))

    def test_admin_still_can_do_everything(self):
        self.client.force_login(User.objects.create_superuser('boss', password='Popcorn!2026'))
        self.assertEqual(self.client.get(reverse('movies:movie_create')).status_code, 200)
        self.assertContains(self.detail(), 'review-delete')
        self.assertContains(self.detail(), '<span class="nav-role">Admin</span>')


# ---------- Team page: admins give roles ----------

class TeamPageTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser('boss', password='Popcorn!2026')
        self.sara = User.objects.create_user('sara', password='Popcorn!2026')
        self.editors = Group.objects.get(name='Editors')
        self.moderators = Group.objects.get(name='Moderators')

    def set_role(self, member, role):
        return self.client.post(reverse('accounts:team_set_role', args=[member.id]), {'role': role})

    def test_only_admins_can_open_the_team_page(self):
        self.assertRedirects(self.client.get(reverse('accounts:team')),
                             f"{reverse('accounts:login')}?next={reverse('accounts:team')}")
        self.client.force_login(self.sara)
        self.assertRedirects(self.client.get(reverse('accounts:team')), reverse('main:home'))
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('accounts:team')), 'sara')

    def test_team_link_only_for_admins(self):
        self.client.force_login(self.sara)
        self.assertNotContains(self.client.get('/'), reverse('accounts:team'))
        self.client.force_login(self.admin)
        self.assertContains(self.client.get('/'), reverse('accounts:team'))

    def test_admin_gives_and_changes_a_role(self):
        self.client.force_login(self.admin)
        response = self.set_role(self.sara, 'editor')
        self.assertRedirects(response, reverse('accounts:team'))
        self.assertEqual(list(self.sara.groups.all()), [self.editors])
        self.assertIn('sara is now an Editor.', [str(m) for m in get_messages(response.wsgi_request)])

        # Changing the role replaces the old one: never both at once
        self.set_role(self.sara, 'moderator')
        self.assertEqual(list(self.sara.groups.all()), [self.moderators])

        self.set_role(self.sara, 'user')
        self.assertFalse(self.sara.groups.exists())

    def test_role_change_keeps_other_groups(self):
        other = Group.objects.create(name='Beta testers')
        self.sara.groups.add(other)
        self.client.force_login(self.admin)
        self.set_role(self.sara, 'editor')
        self.assertEqual(set(self.sara.groups.all()), {other, self.editors})

    def test_cannot_change_an_admin_or_use_a_fake_role(self):
        self.client.force_login(self.admin)
        self.set_role(self.admin, 'moderator')
        self.assertFalse(self.admin.groups.exists())
        self.set_role(self.sara, 'superstar')
        self.assertFalse(self.sara.groups.exists())

    def test_non_admins_cannot_change_roles(self):
        self.client.force_login(self.sara)
        self.set_role(self.sara, 'editor')
        self.assertFalse(self.sara.groups.exists())

    def test_get_request_changes_nothing(self):
        self.client.force_login(self.admin)
        self.client.get(reverse('accounts:team_set_role', args=[self.sara.id]), {'role': 'editor'})
        self.assertFalse(self.sara.groups.exists())

    def test_search_and_role_filter(self):
        omar = User.objects.create_user('omar', password='Popcorn!2026')
        omar.groups.add(self.moderators)
        self.client.force_login(self.admin)
        self.assertEqual(self.names({'q': 'sar'}), ['sara'])
        self.assertEqual(self.names({'role': 'moderator'}), ['omar'])
        self.assertEqual(self.names({'role': 'admin'}), ['boss'])

    def names(self, params):
        response = self.client.get(reverse('accounts:team'), params)
        return [member.username for member in response.context['members']]

    def test_current_role_is_highlighted(self):
        self.sara.groups.add(self.editors)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('accounts:team')),
                            'class="role-option current" aria-pressed="true">Editor</button>')


class ProfileAdminTests(TestCase):

    def test_profiles_list_shows_roles(self):
        admin = User.objects.create_superuser('boss', password='Popcorn!2026')
        sara = User.objects.create_user('sara', password='Popcorn!2026')
        sara.groups.add(Group.objects.get(name='Moderators'))
        Profile.objects.create(user=admin)
        Profile.objects.create(user=sara)
        self.client.force_login(admin)
        response = self.client.get('/admin/accounts/profile/')
        self.assertContains(response, '<td class="field-role">Moderators</td>', html=True)
        self.assertContains(response, '<td class="field-role">Admin</td>', html=True)
