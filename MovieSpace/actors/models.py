from django.db import models


class Actor(models.Model):
    name = models.CharField(max_length=120)
    bio = models.TextField()
    avatar = models.ImageField(upload_to="actors/avatars/", blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
