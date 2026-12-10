
from django.db import models


class Actor(models.Model):
    name = models.CharField(max_length=150)
    bio = models.TextField()
    avatar = models.ImageField(upload_to="actors/avatars/")

    def __str__(self):
        return self.name
