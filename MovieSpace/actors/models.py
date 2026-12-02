from django.db import models

# Create your models here.

class Actors(models.Model):

    name = models.CharField(max_length=255)
    bio = models.TextField()
    avatar = models.ImageField(upload_to='actors/')

    def __str__(self):
        return self.title