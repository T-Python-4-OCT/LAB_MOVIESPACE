from django.db import models
from django.contrib.auth.models import User
from movies.models import Movie


class Account(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    about = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    twitter_link = models.URLField(blank=True)

    def __str__(self):
        return self.user.username

class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)