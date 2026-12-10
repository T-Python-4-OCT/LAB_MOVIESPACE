from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    about = models.TextField(blank=True)
    avatar = models.ImageField(upload_to="accounts/avatars/", blank=True)
    imdb_url = models.URLField("IMDb profile", blank=True)

    def __str__(self):
        return f"Profile {self.user.username}"


class Bookmark(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    movie = models.ForeignKey(
        "movies.Movie",
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "movie"],
                name="unique_user_movie_bookmark",
            )
        ]

    def __str__(self):
        return f"{self.user} bookmarked {self.movie}"
