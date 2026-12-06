import re

from django.db import models
from django.utils.translation import gettext_lazy as _

from actors.models import Actor


class Movie(models.Model):
    class Category(models.TextChoices):
        ACTION = "action", _("Action")
        ADVENTURE = "adventure", _("Adventure")
        ANIMATION = "animation", _("Animation")
        BIOGRAPHY = "biography", _("Biography")
        COMEDY = "comedy", _("Comedy")
        CRIME = "crime", _("Crime")
        DRAMA = "drama", _("Drama")
        FANTASY = "fantasy", _("Fantasy")
        HORROR = "horror", _("Horror")
        ROMANCE = "romance", _("Romance")
        SCI_FI = "sci_fi", _("Sci-Fi")
        THRILLER = "thriller", _("Thriller")

    class AgeRating(models.TextChoices):
        G = "G", _("G (All ages)")
        PG = "PG", "PG"
        PG_13 = "PG-13", "PG-13"
        AGE_16 = "16+", "16+"
        R = "R", "R"
        AGE_18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=32, choices=Category.choices, default=Category.DRAMA)
    age_rating = models.CharField(max_length=8, choices=AgeRating.choices, default=AgeRating.PG)
    # Through model keeps the billing order (top-billed actors first), like IMDb
    cast = models.ManyToManyField(Actor, through="Casting", related_name="movies", blank=True)
    featured_image = models.ImageField(upload_to="movies/", default="movies/default.jpg")
    director = models.CharField(max_length=128, blank=True)
    runtime = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Length in minutes")
    trailer_url = models.URLField(max_length=300, blank=True, help_text="A YouTube link to the trailer")
    likes = models.PositiveIntegerField(default=0, editable=False)

    class Meta:
        ordering = ["-release_year", "title"]

    def __str__(self):
        return f"{self.title} ({self.release_year})"

    @property
    def runtime_display(self):
        if not self.runtime:
            return ""
        hours, minutes = divmod(self.runtime, 60)
        if not hours:
            return f"{minutes}m"
        return f"{hours}h {minutes}m" if minutes else f"{hours}h"

    @property
    def youtube_id(self):
        """Extract the video id from youtube.com/watch?v=, youtu.be/ or /embed/ links."""
        url = self.trailer_url or ""
        match = re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([\w-]{11})", url)
        return match.group(1) if match else ""


class Casting(models.Model):
    """One actor in a movie's cast. New actors added from the form go to the end of the list."""
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    actor = models.ForeignKey(Actor, on_delete=models.CASCADE)
    billing_order = models.PositiveSmallIntegerField(default=100)

    class Meta:
        ordering = ["billing_order", "id"]
        constraints = [models.UniqueConstraint(fields=["movie", "actor"], name="unique_actor_per_movie")]

    def __str__(self):
        return f"{self.actor} in {self.movie}"


class Review(models.Model):
    class Score(models.IntegerChoices):
        ONE = 1, _("Poor")
        TWO = 2, _("Fair")
        THREE = 3, _("Good")
        FOUR = 4, _("Very good")
        FIVE = 5, _("Excellent")

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    name = models.CharField(max_length=80, blank=True)
    title = models.CharField(max_length=120, blank=True)
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=Score.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.score}/5 on {self.movie.title}"


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="movies/gallery/")

    def __str__(self):
        return f"Image #{self.id} of {self.movie.title}"
