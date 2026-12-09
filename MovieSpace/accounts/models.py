
from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    bio = models.TextField(blank=True)

    profile_picture = models.ImageField(
        upload_to='images/avatars/',
        default='images/avatars/avatar.jpg',
        blank=True,
        null=True
    )

    twitter_link = models.URLField(
        blank=True,
        null=True
    )

    favorite_movies = models.ManyToManyField(
        'movies.Movie',
        blank=True,
        related_name='favorited_by'
    )

    def __str__(self):
        return self.user.username
