from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.conf import settings

from .localization import is_arabic, movie_text


class Movie(models.Model):
    CATEGORIES = [
        (category, category)
        for category in [
            "Action",
            "Adventure",
            "Animation",
            "Comedy",
            "Drama",
            "Horror",
            "Science Fiction",
            "Thriller",
        ]
    ]
    AGE_RATINGS = [(rating, rating) for rating in ["G", "PG", "PG-13", "16+", "18+"]]
    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1888), MaxValueValidator(2100)]
    )
    category = models.CharField(max_length=30, choices=CATEGORIES)
    runtime_minutes = models.PositiveSmallIntegerField(
        "runtime (minutes)",
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        help_text="Length of the film in whole minutes, for example 169.",
    )
    age_rating = models.CharField(max_length=10, choices=AGE_RATINGS)
    cast = models.ManyToManyField("actors.Actor", related_name="movies", blank=True)
    featured_image = models.ImageField(upload_to="movies/")
    imdb_id = models.CharField(max_length=12, blank=True)
    imdb_rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    imdb_votes = models.PositiveIntegerField(null=True, blank=True)
    imdb_updated_at = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-release_year", "title"]

    def __str__(self):
        return self.display_title

    @property
    def display_title(self):
        # Keep the original film name in both interfaces; Arabic aliases remain searchable.
        return self.title

    @property
    def display_description(self):
        return movie_text(self, "description")

    @property
    def runtime_display(self):
        """Format a known runtime without inventing a length for missing data."""
        if self.runtime_minutes is None:
            return ""
        hours, minutes = divmod(self.runtime_minutes, 60)
        if is_arabic():
            return f"{hours} س {minutes} د" if hours and minutes else (f"{hours} س" if hours else f"{minutes} د")
        if not hours:
            return f"{minutes} min"
        return f"{hours}h {minutes}m" if minutes else f"{hours}h"


class Review(models.Model):
    # Old anonymous examples retain their text and score; new site reviews set the signed-in user.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        related_name="movie_reviews", null=True, blank=True,
    )
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    text = models.TextField(max_length=5000)
    score = models.PositiveSmallIntegerField(
        choices=[(i, str(i)) for i in range(1, 6)],
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="gallery/")


class Bookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookmarks")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="bookmarks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "movie"], name="unique_user_movie_bookmark")]
