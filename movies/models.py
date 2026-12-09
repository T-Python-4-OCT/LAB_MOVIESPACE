from django.db import models
from actors.models import Actor
from django.contrib.auth.models import User


class Movie(models.Model):
    class Category(models.TextChoices):
        ACTION = "action", "Action"
        ANIMATION = "animation", "Animation"
        COMEDY = "comedy", "Comedy"
        DRAMA = "drama", "Drama"
        HORROR = "horror", "Horror"
        SCIFI = "sci-fi", "Sci-Fi"

    class AgeRating(models.TextChoices):
        PG = "PG", "PG"
        PG13 = "PG-13", "PG-13"
        AGE16 = "16+", "16+"
        AGE18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=20, choices=Category.choices)
    age_rating = models.CharField(max_length=10, choices=AgeRating.choices)
    cast = models.ManyToManyField(Actor, blank=True, related_name="movies")
    featured_image = models.ImageField(upload_to="movies/featured/")

    def __str__(self):
        return self.title


class Review(models.Model):
    class Score(models.IntegerChoices):
        ONE = 1, "1"
        TWO = 2, "2"
        THREE = 3, "3"
        FOUR = 4, "4"
        FIVE = 5, "5"

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reviews", null=True, blank=True)
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=Score.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.movie.title} - {self.score}/5"


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="movies/gallery/")

    def __str__(self):
        return f"Image for {self.movie.title}"