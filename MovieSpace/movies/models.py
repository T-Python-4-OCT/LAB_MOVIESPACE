from django.core.validators import MaxValueValidator, MinValueValidator
from django.conf import settings
from django.db import models


class Movie(models.Model):
    class Category(models.TextChoices):
        ACTION = "action", "Action"
        ADVENTURE = "adventure", "Adventure"
        ANIMATION = "animation", "Animation"
        COMEDY = "comedy", "Comedy"
        CRIME = "crime", "Crime"
        DOCUMENTARY = "documentary", "Documentary"
        DRAMA = "drama", "Drama"
        FANTASY = "fantasy", "Fantasy"
        HORROR = "horror", "Horror"
        MYSTERY = "mystery", "Mystery"
        ROMANCE = "romance", "Romance"
        SCI_FI = "sci-fi", "Sci-Fi"
        THRILLER = "thriller", "Thriller"

    class AgeRating(models.TextChoices):
        G = "G", "G"
        PG = "PG", "PG"
        PG_13 = "PG-13", "PG-13"
        R = "R", "R"
        AGE_16 = "16+", "16+"
        AGE_18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1888), MaxValueValidator(2100)]
    )
    rating = models.DecimalField(
        "rating out of 10",
        max_digits=4,
        decimal_places=1,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        blank=True,
        null=True,
    )
    age_rating = models.CharField(max_length=5, choices=AgeRating.choices)
    cast = models.ManyToManyField("actors.Actor", related_name="movies", blank=True)
    featured_image = models.ImageField(upload_to="movies/featured/", blank=True)

    class Meta:
        ordering = ["-release_year", "title"]

    def __str__(self):
        return self.title

    def get_category_display(self):
        labels = dict(self.Category.choices)
        return ", ".join(
            labels[item.category] for item in self.movie_categories.all()
        )


class MovieCategory(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="movie_categories",
    )
    category = models.CharField(max_length=20, choices=Movie.Category.choices)

    class Meta:
        ordering = ["category"]
        constraints = [
            models.UniqueConstraint(
                fields=["movie", "category"],
                name="unique_movie_category",
            )
        ]

    def __str__(self):
        return f"{self.get_category_display()} — {self.movie}"


class Review(models.Model):
    class Score(models.IntegerChoices):
        ONE = 1, "1 / 5"
        TWO = 2, "2 / 5"
        THREE = 3, "3 / 5"
        FOUR = 4, "4 / 5"
        FIVE = 5, "5 / 5"

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="movie_reviews",
        null=True,
        blank=True,
    )
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=Score.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.score}/5 review for {self.movie}"


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="movies/gallery/")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"Gallery image for {self.movie}"
