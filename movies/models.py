from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from actors.models import Actor


class Movie(models.Model):

    class Category(models.TextChoices):
        ACTION = "action", "Action"
        COMEDY = "comedy", "Comedy"
        DRAMA = "drama", "Drama"
        HORROR = "horror", "Horror"
        THRILLER = "thriller", "Thriller"
        SCI_FI = "sci_fi", "Sci-Fi"
        ANIMATION = "animation", "Animation"
        ROMANCE = "romance", "Romance"

    class AgeRating(models.TextChoices):
        G = "G", "G (All ages)"
        PG = "PG", "PG"
        AGE_13 = "13+", "13+"
        AGE_16 = "16+", "16+"
        AGE_18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1888), MaxValueValidator(2100)]
    )
    category = models.CharField(max_length=20, choices=Category.choices)
    age_rating = models.CharField(max_length=5, choices=AgeRating.choices)
    cast = models.ManyToManyField(Actor, related_name="movies", blank=True)
    featured_image = models.ImageField(upload_to="movies/featured/")

    def __str__(self):
        return f"{self.title} ({self.release_year})"


class Review(models.Model):
    SCORE_CHOICES = [
        (1, "1 - Bad"),
        (2, "2 - Weak"),
        (3, "3 - Okay"),
        (4, "4 - Good"),
        (5, "5 - Excellent"),
    ]

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews",
    )
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=SCORE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        author = self.user.username if self.user else "Anonymous"
        return f"{author}: {self.score}/5 on {self.movie.title}"


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="movies/gallery/")

    def __str__(self):
        return f"Image for {self.movie.title}"


class FeaturedMovie(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    chosen_at = models.DateTimeField()

    def __str__(self):
        return f"{self.movie.title} (since {self.chosen_at:%Y-%m-%d %H:%M})"