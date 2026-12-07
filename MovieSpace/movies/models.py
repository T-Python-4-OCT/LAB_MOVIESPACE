from django.db import models
from actors.models import Actor


class Movie(models.Model):

    class Category(models.TextChoices):
        ACTION = "action", "Action"
        HORROR = "horror", "Horror"
        COMEDY = "comedy", "Comedy"
        DRAMA = "drama", "Drama"
        SCI_FI = "sci_fi", "Sci-Fi"
        ROMANCE = "romance", "Romance"
        ANIMATION = "animation", "Animation"

    class AgeRating(models.TextChoices):
        G = "G", "G"
        PG = "PG", "PG"
        PG13 = "PG-13", "PG-13"
        AGE16 = "16+", "16+"
        AGE18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(
        max_length=20,
        choices=Category.choices
    )
    age_rating = models.CharField(
        max_length=10,
        choices=AgeRating.choices
    )
    cast = models.ManyToManyField(
        Actor,
        related_name="movies"
    )
    featured_image = models.ImageField(upload_to="movies/")
    trailer_url = models.URLField(blank=True)

    def __str__(self):
        return self.title

    
class Review(models.Model):

    SCORE_CHOICES = [
        (1, "1"),
        (2, "2"),
        (3, "3"),
        (4, "4"),
        (5, "5"),
    ]

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    text = models.TextField()
    score = models.PositiveSmallIntegerField(
        choices=SCORE_CHOICES
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.movie.title} - {self.score}/5"


class MovieImage(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="gallery"
    )
    image = models.ImageField(upload_to="movies/gallery/")

    def __str__(self):
        return f"{self.movie.title} - Gallery Image"