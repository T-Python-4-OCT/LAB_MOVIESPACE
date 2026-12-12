from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from actors.models import Actor
from django.conf import settings


class Movie(models.Model):

    class Category(models.TextChoices):
        ACTION = "action", "Action"
        COMEDY = "comedy", "Comedy"
        DRAMA = "drama", "Drama"
        HORROR = "horror", "Horror"
        SCI_FI = "sci_fi", "Sci-Fi"
        ROMANCE = "romance", "Romance"
        ANIMATION = "animation", "Animation"
        THRILLER = "thriller", "Thriller"

    class AgeRating(models.TextChoices):
        G = "G", "G (All ages)"
        PG = "PG", "PG"
        PG_13 = "PG-13", "PG-13"
        AGE_16 = "16+", "16+"
        AGE_18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1888), MaxValueValidator(2100)]
    )
    category = models.CharField(max_length=20, choices=Category.choices)
    age_rating = models.CharField(max_length=10, choices=AgeRating.choices)
    cast = models.ManyToManyField(Actor, related_name="movies", blank=True)
    featured_image = models.ImageField(upload_to="movies/")

    def __str__(self):
        return f"{self.title} ({self.release_year})"


class Review(models.Model):

    class Score(models.IntegerChoices):
        ONE = 1, "⭐ 1"
        TWO = 2, "⭐ 2"
        THREE = 3, "⭐ 3"
        FOUR = 4, "⭐ 4"
        FIVE = 5, "⭐ 5"

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
        null=True,
        blank=True,
    )
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=Score.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.movie.title} - {self.score}/5"


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="movies/gallery/")

    def __str__(self):
        return f"Image for {self.movie.title}"