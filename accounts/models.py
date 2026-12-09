"""Profile -> the public page of a user: photo, bio, location, favourite genre.

Name and email stay on Django's User (first_name, last_name, email). Every user gets a Profile automatically
when the account is created (see signals.py); the reviews a user wrote are `user.reviews` (reviews app).
"""
from django.conf import settings
from django.db import models
from django.urls import reverse

from movies.models import Movie


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="profiles/", blank=True)
    bio = models.TextField("About me", max_length=500, blank=True)
    location = models.CharField(max_length=80, blank=True)
    favorite_category = models.CharField("Favourite genre", max_length=20, choices=Movie.Category.choices, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

    def get_absolute_url(self):
        return reverse("accounts:profile", args=[self.user.username])

    @property
    def display_name(self):
        return self.user.get_full_name() or self.user.username
