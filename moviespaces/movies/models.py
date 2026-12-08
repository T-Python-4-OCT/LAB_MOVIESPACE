from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.conf import settings

from actors.models import Actor

FIRST_FILM_YEAR = 1888      # the oldest film that still exists
GALLERY_MAX_IMAGES = 10


class Movie(models.Model):
    class Category(models.TextChoices):
        ACTION = "action", "Action"
        ADVENTURE = "adventure", "Adventure"
        ANIMATION = "animation", "Animation"
        COMEDY = "comedy", "Comedy"
        DRAMA = "drama", "Drama"
        HORROR = "horror", "Horror"
        ROMANCE = "romance", "Romance"
        SCIFI = "scifi", "Sci-Fi"
        THRILLER = "thriller", "Thriller"

    class AgeRating(models.TextChoices):
        # Who the movie is suitable for (not how good it is: that is the review score)
        G = "G", "G (All ages)"
        PG = "PG", "PG"
        AGE_13 = "13+", "13+"
        AGE_16 = "16+", "16+"
        AGE_18 = "18+", "18+"

    title = models.CharField(max_length=150)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField(validators=[MinValueValidator(FIRST_FILM_YEAR)])
    category = models.CharField(max_length=20, choices=Category.choices)
    age_rating = models.CharField(max_length=5, choices=AgeRating.choices)
    # ManyToMany: a movie has many actors, and an actor is in many movies.
    # movie.cast.all() -> its actors,  actor.movies.all() -> their movies (related_name)
    cast = models.ManyToManyField(Actor, related_name="movies", blank=True)
    featured_image = models.ImageField(upload_to="movies/featured/")

    class Meta:
        ordering = ["-release_year", "title"]

    def __str__(self) -> str:
        return self.title


class MovieImage(models.Model):
    """One image in a movie's gallery:  movie.gallery.all()"""

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="movies/gallery/")

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.movie.title} - image {self.id}"


class Review(models.Model):
    """A visitor's review of a movie:  movie.reviews.all()"""

    class Score(models.IntegerChoices):
        ONE = 1, "1 - Bad"
        TWO = 2, "2 - Weak"
        THREE = 3, "3 - Good"
        FOUR = 4, "4 - Very good"
        FIVE = 5, "5 - Excellent"

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    # Nullable ONLY to preserve legacy reviews created before authentication existed.
    # Every new review is assigned request.user by the view.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="movie_reviews",
    )
    text = models.TextField()
    score = models.PositiveSmallIntegerField(
        choices=Score.choices, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]      # the newest reviews first

    def __str__(self) -> str:
        return f"{self.movie.title} - {self.score}/5"
