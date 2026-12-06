"""Movies app models.

Movie      -> a movie, with its cast (ManyToMany -> actors.Actor) and director (ForeignKey -> actors.Director)
MovieImage -> extra gallery images of a movie (ForeignKey -> Movie, CASCADE)

Text references ("actors.Actor") are used instead of importing the classes, so the
apps never import each other in a circle.
"""
from datetime import date

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


def max_release_year():
    """Latest accepted release year: five years from today (a callable, so migrations stay stable)."""
    return date.today().year + 5


class Movie(models.Model):

    class Category(models.TextChoices):
        ACTION = "action", "Action"
        HORROR = "horror", "Horror"
        COMEDY = "comedy", "Comedy"
        DRAMA = "drama", "Drama"
        SCI_FI = "sci-fi", "Sci-Fi"
        ROMANCE = "romance", "Romance"

    class AgeRating(models.TextChoices):
        PG = "PG", "PG"
        AGE_13 = "13+", "13+"
        AGE_16 = "16+", "16+"
        AGE_18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1888), MaxValueValidator(max_release_year)],
    )
    category = models.CharField(max_length=20, choices=Category.choices)
    age_rating = models.CharField(max_length=3, choices=AgeRating.choices)
    cast = models.ManyToManyField("actors.Actor", related_name="movies", blank=True)
    director = models.ForeignKey(
        "actors.Director", on_delete=models.SET_NULL, null=True, blank=True, related_name="movies",
    )
    featured_image = models.ImageField(upload_to="movies/posters/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-release_year", "title"]

    def __str__(self):
        return f"{self.title} ({self.release_year})"

    def get_absolute_url(self):
        return reverse("movies:movie_detail", args=[self.pk])


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="movies/gallery/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["uploaded_at", "id"]

    def __str__(self):
        return f"Image #{self.pk} of {self.movie.title}"
