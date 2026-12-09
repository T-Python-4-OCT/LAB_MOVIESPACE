from django.conf import settings
from django.db import models

from actors.models import Actor


class Movie(models.Model):

    class Category(models.TextChoices):
        ACTION = "action", "Action"
        COMEDY = "comedy", "Comedy"
        DRAMA = "drama", "Drama"
        HORROR = "horror", "Horror"
        ROMANCE = "romance", "Romance"
        SCIFI = "scifi", "Sci-Fi"
        THRILLER = "thriller", "Thriller"
        ANIMATION = "animation", "Animation"

    class AgeRating(models.TextChoices):
        G = "G", "G"
        PG = "PG", "PG"
        AGE_13 = "13+", "13+"
        AGE_16 = "16+", "16+"
        AGE_18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=20, choices=Category.choices)
    age_rating = models.CharField(max_length=5, choices=AgeRating.choices)
    cast = models.ManyToManyField(Actor, related_name="movies", blank=True)
    featured_image = models.ImageField(upload_to="movies/")

    def __str__(self):
        return self.title


class Review(models.Model):

    class Score(models.IntegerChoices):
        ONE = 1, "1 - Poor"
        TWO = 2, "2 - Fair"
        THREE = 3, "3 - Good"
        FOUR = 4, "4 - Very Good"
        FIVE = 5, "5 - Excellent"

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews", null=True, blank=True)
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=Score.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        author = self.user.username if self.user else "Anonymous"
        return f"{author} on {self.movie.title} - {self.score}/5"


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="gallery/")

    def __str__(self):
        return f"Image for {self.movie.title}"
