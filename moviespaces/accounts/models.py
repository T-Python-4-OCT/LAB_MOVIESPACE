"""One-to-one user profile and many-to-many saved favorite films."""
from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    bio = models.TextField(max_length=1000, blank=True)
    avatar = models.ImageField(upload_to="profiles/avatars/", blank=True)
    favorite_movies = models.ManyToManyField(
        "movies.Movie", blank=True, related_name="favorited_by_profiles"
    )

    bookmarked_movies = models.ManyToManyField(
        "movies.Movie", blank=True, related_name="bookmarked_by_profiles",
        help_text="Movies saved to watch later (independent of Favorites).",
    )

    def __str__(self):
        return f"{self.user.username}'s profile"
