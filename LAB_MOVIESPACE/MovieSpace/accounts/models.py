from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    avatar = models.ImageField(
        upload_to='profiles/',
        blank=True
    )

    bio = models.TextField(
        blank=True
    )

    birth_date = models.DateField(
        null=True,
        blank=True
    )

    city = models.CharField(
        max_length=100,
        blank=True
    )

    def __str__(self):
        return self.user.username