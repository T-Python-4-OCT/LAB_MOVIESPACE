from datetime import timedelta
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from movies.tests import upload
from .models import Profile


class OneToOneProfileTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        media = override_settings(MEDIA_ROOT=directory.name)
        media.enable()
        self.addCleanup(media.disable)
        self.user = get_user_model().objects.create_user("profile_viewer")
        self.other = get_user_model().objects.create_user("other_viewer")
        self.client.force_login(self.user)

    def data(self, **values):
        data = {"username": self.user.username, "first_name": "New name", "last_name": "",
                "email": "viewer@example.com", "city": "Riyadh", "birth_date": "2000-01-02", "bio": "I love cinema."}
        data.update(values)
        return data

    def test_profile_created_automatically_and_one_to_one_is_enforced(self):
        self.assertEqual(self.user.profile.user, self.user)
        self.user.save()
        self.assertEqual(Profile.objects.filter(user=self.user).count(), 1)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Profile.objects.create(user=self.user)

    def test_update_photo_and_details_only_on_own_profile(self):
        response = self.client.post(reverse("profile"), self.data(avatar=upload("avatar.png"), user=self.other.pk))
        self.assertRedirects(response, reverse("profile"))
        details = Profile.objects.get(user=self.user)
        self.assertEqual(details.city, "Riyadh")
        self.assertEqual(str(details.birth_date), "2000-01-02")
        self.assertTrue(details.avatar.storage.exists(details.avatar.name))
        self.assertEqual(self.other.profile.city, "")
        self.assertContains(self.client.get(reverse("profile")), details.avatar.url)

    def test_invalid_details_prevent_user_changes(self):
        tomorrow = timezone.localdate() + timedelta(days=1)
        response = self.client.post(reverse("profile"), self.data(birth_date=tomorrow.isoformat()))
        self.assertIn("birth_date", response.context["details_form"].errors)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "")
        self.assertEqual(self.user.profile.city, "")

    def test_rejects_invalid_image_and_can_clear_existing_avatar(self):
        response = self.client.post(reverse("profile"), self.data(avatar=SimpleUploadedFile("fake.jpg", b"not an image")))
        self.assertIn("avatar", response.context["details_form"].errors)
        self.client.post(reverse("profile"), self.data(avatar=upload()))
        self.client.post(reverse("profile"), self.data(**{"avatar-clear": "on"}))
        self.assertFalse(Profile.objects.get(user=self.user).avatar)

    def test_profile_failure_rolls_back_account_edit(self):
        original = Profile.save
        def fail_after_save(instance, *args, **kwargs):
            original(instance, *args, **kwargs)
            raise IntegrityError("Simulated profile failure")
        with patch.object(Profile, "save", fail_after_save):
            with self.assertRaises(IntegrityError):
                self.client.post(reverse("profile"), self.data())
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "")
        self.assertEqual(self.user.profile.city, "")

    def test_deleting_user_cascades_to_profile(self):
        pk = self.user.profile.pk
        self.user.delete()
        self.assertFalse(Profile.objects.filter(pk=pk).exists())
