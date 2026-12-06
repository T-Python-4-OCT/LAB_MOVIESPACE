from django.db import models


class Actor(models.Model):

    name = models.CharField(max_length=100)

    bio = models.TextField()

    avatar = models.ImageField(
        upload_to='actors/'
    )

    def __str__(self):
        return self.name
    
    
cast = models.ManyToManyField(
    'actors.Actor',
    related_name='movies',
    blank=True
)