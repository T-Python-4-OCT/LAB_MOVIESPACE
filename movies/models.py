from django.db import models


class Movie(models.Model):
    CATEGORY_CHOICES = [
        ("Action", "Action"),
        ("Adventure", "Adventure"),
        ("Crime", "Crime"),
        ("Drama", "Drama"),
        ("Sci-Fi", "Sci-Fi"),
        ("Thriller", "Thriller"),
        ("Comedy", "Comedy"),
        ("Romance", "Romance"),
        ("Western", "Western"),
    ]
    AGE_RATING_CHOICES = [
        ("G", "G"),
        ("PG", "PG"),
        ("PG-13", "PG-13"),
        ("16+", "16+"),
        ("18+", "18+"),
    ]

    title = models.CharField(max_length=180)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    age_rating = models.CharField(max_length=10, choices=AGE_RATING_CHOICES)
    cast = models.ManyToManyField("actors.Actor", related_name="movies", blank=True)
    poster_url = models.URLField(blank=True, help_text="IMDb poster image URL.")
    featured_image = models.ImageField(upload_to="movies/", blank=True, null=True)

    class Meta:
        ordering = ["-release_year", "title"]

    def __str__(self):
        return f"{self.title} ({self.release_year})"

    @property
    def image_url(self):
        return self.featured_image.url if self.featured_image else self.poster_url

    @property
    def average_score(self):
        result = self.reviews.aggregate(value=models.Avg("score"))["value"]
        return round(result, 1) if result else None


class MovieCredit(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="credits")
    person_name = models.CharField(max_length=120)
    role = models.CharField(max_length=80)

    class Meta:
        ordering = ["role", "person_name"]

    def __str__(self):
        return f"{self.person_name} — {self.role}"


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="movies/gallery/", blank=True)
    external_url = models.URLField(blank=True, help_text="Or enter an image URL.")
    caption = models.CharField(max_length=160, blank=True)

    def __str__(self):
        return self.caption or f"Image for {self.movie.title}"