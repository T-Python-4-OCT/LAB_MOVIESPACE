from django.db import models
from django.urls import reverse


class Actor(models.Model):
    name = models.CharField(max_length=160)
    bio = models.TextField()
    avatar = models.ImageField(upload_to='actors/')

    class Meta:
        ordering = ['name', 'pk']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('actors:detail', args=[self.pk])
