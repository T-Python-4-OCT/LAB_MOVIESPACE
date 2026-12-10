
from django.db import models
from actors.models import Actor
from django.conf import settings

class Movie(models.Model):
    class Category(models.TextChoices):
        ACTION = "action", "Action"
        ADVENTURE = "adventure", "Adventure"
        COMEDY = "comedy", "Comedy"
        DRAMA = "drama", "Drama"
        FANTASY = "fantasy", "Fantasy"
        HORROR = "horror", "Horror"
        SCI_FI = "sci_fi", "Sci-Fi"
        THRILLER = "thriller", "Thriller"

    class AgeRating(models.TextChoices):
        G = "G", "G"
        PG = "PG", "PG"
        PG_13 = "PG-13", "PG-13"
        SIXTEEN = "16+", "16+"
        EIGHTEEN = "18+", "18+"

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
        related_name="movies",
        blank=True
    )
    featured_image = models.ImageField(
        upload_to="movies/featured/"
    )

    def __str__(self):
        return self.title


class Review(models.Model):
    class Score(models.IntegerChoices):
        ONE = 1, "1 Star"
        TWO = 2, "2 Stars"
        THREE = 3, "3 Stars"
        FOUR = 4, "4 Stars"
        FIVE = 5, "5 Stars"

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    text = models.TextField()
    score = models.PositiveSmallIntegerField(
        choices=Score.choices
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.movie.title} - {self.score}/5"
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="movie_reviews",
        null=True,
        blank=True,
    )
        


class MovieImage(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="gallery"
    )
    image = models.ImageField(
        upload_to="movies/gallery/"
    )

    def __str__(self):
        return f"{self.movie.title} - Image {self.pk}"
