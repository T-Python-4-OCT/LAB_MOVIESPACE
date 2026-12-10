import re

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from actors.models import Actor

from .colors import poster_color


class Movie(models.Model):
    class Category(models.TextChoices):
        ACTION = "action", _("Action")
        COMEDY = "comedy", _("Comedy")
        DRAMA = "drama", _("Drama")
        HORROR = "horror", _("Horror")
        SCI_FI = "sci-fi", _("Sci-Fi")
        ROMANCE = "romance", _("Romance")
        ANIMATION = "animation", _("Animation")
        THRILLER = "thriller", _("Thriller")

    class AgeRating(models.TextChoices):
        G = "G", "G"
        PG = "PG", "PG"
        PG13 = "PG-13", "PG-13"
        AGE16 = "16+", "16+"
        AGE18 = "18+", "18+"

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=20, choices=Category.choices)
    age_rating = models.CharField(max_length=10, choices=AgeRating.choices)
    cast = models.ManyToManyField(Actor, related_name="movies", blank=True)
    featured_image = models.ImageField(upload_to="movies/featured/", blank=True)
    trailer_url = models.URLField(max_length=300, blank=True,
                                  help_text="A YouTube link to the trailer, e.g. https://www.youtube.com/watch?v=...")
    imdb_id = models.CharField("IMDb ID", max_length=12, blank=True,
                               validators=[RegexValidator(r"^tt\d{7,9}$", "An IMDb ID looks like tt0111161.")],
                               help_text="From the IMDb page address, e.g. tt0111161")
    imdb_rating = models.DecimalField("IMDb rating", max_digits=3, decimal_places=1, null=True, blank=True,
                                      validators=[MinValueValidator(1), MaxValueValidator(10)],
                                      help_text="The score out of 10 shown on IMDb, e.g. 9.3")
    theme_color = models.CharField(max_length=7, blank=True, editable=False)

    class Meta:
        ordering = ["-release_year", "title"]
        verbose_name = _("movie")
        verbose_name_plural = _("movies")

    def __str__(self):
        return f"{self.title} ({self.release_year})"

    def save(self, *args, **kwargs):
        image = self.featured_image
        if not image:
            self.theme_color = ""
        elif not image._committed or not self.theme_color:
            self.theme_color = poster_color(image)
        super().save(*args, **kwargs)

    @property
    def trailer_id(self):
        return youtube_id(self.trailer_url)

    @property
    def trailer_embed_url(self):
        if not self.trailer_id:
            return ""
        return f"https://www.youtube-nocookie.com/embed/{self.trailer_id}?autoplay=1&rel=0"

    @property
    def theme_style(self):
        if not self.theme_color:
            return ""
        r, g, b = (int(self.theme_color[i:i + 2], 16) for i in (1, 3, 5))
        on_accent = "#0b0b14" if (0.299 * r + 0.587 * g + 0.114 * b) > 160 else "#ffffff"
        return f"--accent: {self.theme_color}; --accent-rgb: {r}, {g}, {b}; --on-accent: {on_accent}"

    @property
    def imdb_url(self):
        return f"https://www.imdb.com/title/{self.imdb_id}/" if self.imdb_id else ""

    @property
    def backdrop(self):
        first = self.gallery.first()
        return first.image if first else None


YOUTUBE_ID = re.compile(
    r"(?:youtube(?:-nocookie)?\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/|live/)|youtu\.be/)([A-Za-z0-9_-]{11})"
)


def youtube_id(url):
    match = YOUTUBE_ID.search(url or "")
    return match.group(1) if match else ""


class Review(models.Model):
    class Score(models.IntegerChoices):
        ONE = 1, _("1 - Poor")
        TWO = 2, _("2 - Fair")
        THREE = 3, _("3 - Good")
        FOUR = 4, _("4 - Very good")
        FIVE = 5, _("5 - Excellent")

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews", null=True, blank=True)
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=Score.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("review")
        verbose_name_plural = _("reviews")

    def __str__(self):
        return f"{self.movie.title} - {self.score}/5"


class Bookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookmarks")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="bookmarks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = _("bookmark")
        verbose_name_plural = _("bookmarks")
        constraints = [models.UniqueConstraint(fields=["user", "movie"], name="unique_bookmark")]

    def __str__(self):
        return f"{self.user} - {self.movie.title}"


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="movies/gallery/")

    class Meta:
        ordering = ["id"]
        verbose_name = _("gallery image")
        verbose_name_plural = _("gallery images")

    def __str__(self):
        return f"Image for {self.movie.title}"
