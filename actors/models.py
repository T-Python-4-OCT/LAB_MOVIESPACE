from django.db import models

from movies.localization import actor_text


class Actor(models.Model):
    name = models.CharField(max_length=150)
    bio = models.TextField()
    avatar = models.ImageField(upload_to="actors/")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.display_name

    @property
    def display_name(self):
        return actor_text(self, "name")

    @property
    def display_bio(self):
        return actor_text(self, "bio")
