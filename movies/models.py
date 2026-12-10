from django.db import models

# Create your models here.



class Movie(models.Model):
    class Category(models.TextChoices):
        ACTION = "action", "Action"
        COMEDY = "comedy", "Comedy"
        DRAMA = "drama", "Drama"
        HORROR = "horror", "Horror"
        ROMANCE = "romance", "Romance"
        SCI_FI = "sci_fi", "Sci-Fi"
        THRILLER = "thriller", "Thriller"
        OTHER = "other", "Other"
    background_image = models.ImageField(
    upload_to="movies/backgrounds/",
    blank=True,
    null=True,
)

    class AgeRating(models.TextChoices):
        G = "G", "G"
        PG = "PG", "PG"
        PG_13 = "PG-13", "PG-13"
        SIXTEEN_PLUS = "16+", "16+"
        EIGHTEEN_PLUS = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=20, choices=Category.choices)
    age_rating = models.CharField(max_length=10, choices=AgeRating.choices)
    cast = models.ManyToManyField("actors.Actor", related_name="movies", blank=True)
    featured_image = models.ImageField(upload_to="movies/featured/")

    def __str__(self):
        return self.title


class MovieImage(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="gallery",
    )
    image = models.ImageField(upload_to="movies/gallery/")

    def __str__(self):
        return f"Image for {self.movie.title}"