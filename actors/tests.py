from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import TestCase, override_settings
from core.tests import upload
from django.urls import reverse

from .models import Actor


@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.InMemoryStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class ActorPermissionTests(TestCase):
    def setUp(self):
        self.actor = Actor.objects.create(name='Cast member', bio='Biography', avatar=upload())
        self.detail = self.actor.get_absolute_url()
        self.add = reverse('actors:add')
        self.edit = reverse('actors:edit', args=[self.actor.pk])
        self.delete = reverse('actors:delete', args=[self.actor.pk])

    def test_guests_members_and_staff_without_permission(self):
        for role in ('guest', 'member', 'staff'):
            with self.subTest(role=role):
                if role != 'guest':
                    self.client.force_login(get_user_model().objects.create_user(role, is_staff=role == 'staff'))
                self.assertNotContains(self.client.get(reverse('actors:list')), self.add)
                detail = self.client.get(self.detail)
                self.assertNotContains(detail, self.edit)
                self.assertNotContains(detail, self.delete)
                for path in (self.add, self.edit, self.delete):
                    for response in (self.client.get(path), self.client.post(path, {'name': 'Changed', 'bio': 'Changed'})):
                        if role == 'guest':
                            self.assertRedirects(response, reverse('core:login') + '?next=' + path)
                        else:
                            self.assertEqual(response.status_code, 403)
                self.actor.refresh_from_db()
                self.assertEqual(self.actor.name, 'Cast member')

    def test_delegated_permissions_are_independent(self):
        group = Group.objects.create(name='Cast editors')
        group.permissions.add(Permission.objects.get(content_type__app_label='actors', codename='change_actor'))
        editor = get_user_model().objects.create_user('cast-editor')
        editor.groups.add(group)
        self.client.force_login(editor)
        detail = self.client.get(self.detail)
        self.assertContains(detail, self.edit)
        self.assertNotContains(detail, self.delete)
        self.assertRedirects(self.client.post(self.edit, {'name': 'Updated', 'bio': 'Biography'}), self.detail)
        self.assertEqual(self.client.get(self.add).status_code, 403)
        self.assertEqual(self.client.post(self.delete).status_code, 403)
        editor.groups.clear()
        editor.user_permissions.add(Permission.objects.get(content_type__app_label='actors', codename='add_actor'))
        self.assertEqual(self.client.get(self.add).status_code, 200)
        self.assertEqual(self.client.get(self.edit).status_code, 403)
        editor.user_permissions.add(Permission.objects.get(content_type__app_label='actors', codename='delete_actor'))
        self.assertContains(self.client.get(self.detail), self.delete)
        self.assertEqual(self.client.get(self.delete).status_code, 200)
        self.assertTrue(Actor.objects.filter(pk=self.actor.pk).exists())
        self.assertRedirects(self.client.post(self.delete), reverse('actors:list'))
        self.assertFalse(Actor.objects.filter(pk=self.actor.pk).exists())
