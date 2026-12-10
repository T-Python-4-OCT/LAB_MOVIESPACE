from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Extra information about a user. Each user has exactly one profile (OneToOne)."""

    # OneToOneField = a ForeignKey that is also unique: one user <-> one profile.
    # CASCADE: deleting the user deletes their profile too.
    # related_name='profile' lets us write user.profile
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='profiles/', blank=True)
    bio = models.TextField(max_length=300, blank=True)
    # A normal ForeignKey: many profiles can share the same favorite movie.
    # SET_NULL: if the movie is deleted, the profile stays and the field becomes empty.
    favorite_movie = models.ForeignKey('movies.Movie', on_delete=models.SET_NULL,
                                       null=True, blank=True, related_name='fans')

    def __str__(self):
        return f'Profile of {self.user.username}'
