from django.conf import settings
from django.db import models


class Review(models.Model):
    SCORE_CHOICES = [(score, str(score)) for score in range(1, 6)]
    movie = models.ForeignKey("movies.Movie", on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="movie_reviews",
    )
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=SCORE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.score}/5 — {self.movie.title}"