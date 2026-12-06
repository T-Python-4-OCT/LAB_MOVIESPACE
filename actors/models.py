"""Actors app models.

Actor    -> people who appear in movies (Movie.cast is a ManyToManyField to Actor)
Director -> the person who directed a movie (Movie.director is a ForeignKey to Director)
"""
from django.db import models
from django.urls import reverse


class Actor(models.Model):
    name = models.CharField(max_length=120)
    bio = models.TextField()
    avatar = models.ImageField(upload_to="actors/", blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("actors:actor_detail", args=[self.pk])


class Director(models.Model):
    name = models.CharField(max_length=120)
    bio = models.TextField()
    avatar = models.ImageField(upload_to="directors/", blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("actors:director_detail", args=[self.pk])
