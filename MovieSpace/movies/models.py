from urllib.parse import urlparse, parse_qs
from django.db import models
from django.db.models import Avg
from django.contrib.auth.models import User


class Movie(models.Model):

    class Category(models.TextChoices):
        ACTION = "action", "Action"
        ADVENTURE = "adventure", "Adventure"
        ANIMATION = "animation", "Animation"
        COMEDY = "comedy", "Comedy"
        CRIME = "crime", "Crime"
        DOCUMENTARY = "documentary", "Documentary"
        DRAMA = "drama", "Drama"
        FAMILY = "family", "Family"
        FANTASY = "fantasy", "Fantasy"
        HORROR = "horror", "Horror"
        MYSTERY = "mystery", "Mystery"
        ROMANCE = "romance", "Romance"
        SCI_FI = "sci_fi", "Sci-Fi"
        THRILLER = "thriller", "Thriller"
        WAR = "war", "War"

    class AgeRating(models.TextChoices):
        G = "G", "G"
        PG = "PG", "PG"
        AGE_13 = "13+", "13+"
        AGE_16 = "16+", "16+"
        AGE_18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=32, choices=Category.choices)
    age_rating = models.CharField(max_length=8, choices=AgeRating.choices)
    cast = models.ManyToManyField("actors.Actor", related_name="movies")
    featured_image = models.ImageField(upload_to="movies/featured/")
    trailer_url = models.URLField("YouTube trailer link", blank=True)

    def __str__(self):
        return self.title

    def average_score(self):
        return self.reviews.aggregate(Avg("score"))["score__avg"]

    def trailer_embed_url(self):
        if not self.trailer_url:
            return ""
        url = urlparse(self.trailer_url)
        if url.hostname == "youtu.be":
            video_id = url.path.strip("/")
        elif url.path.startswith(("/embed/", "/shorts/")):
            video_id = url.path.split("/")[2]
        else:
            video_id = parse_qs(url.query).get("v", [""])[0]
        if not video_id:
            return ""
        return f"https://www.youtube.com/embed/{video_id}"


class Review(models.Model):

    class Score(models.IntegerChoices):
        POOR = 1, "1 - Poor"
        FAIR = 2, "2 - Fair"
        GOOD = 3, "3 - Good"
        VERY_GOOD = 4, "4 - Very good"
        EXCELLENT = 5, "5 - Excellent"

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reviews")
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=Score.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.movie.title} - {self.score}"


class MovieImage(models.Model):

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="movies/gallery/")

    def __str__(self):
        return f"Image for {self.movie.title}"
