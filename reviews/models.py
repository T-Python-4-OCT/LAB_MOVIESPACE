"""Reviews app model.

Review -> a signed-in user's review of a movie: a score from 1 to 5 and a text.
Each review belongs to the user who wrote it (`user`). Reviews written before accounts existed keep user=None
and are shown as "Visitor".
The score is the visitor's opinion — it has nothing to do with the movie's age rating.
Average scores are always calculated with ORM aggregation (Avg), never stored.
"""
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Review(models.Model):

    class Score(models.IntegerChoices):
        ONE = 1, "1 – Poor"
        TWO = 2, "2 – Fair"
        THREE = 3, "3 – Good"
        FOUR = 4, "4 – Very good"
        FIVE = 5, "5 – Excellent"

    movie = models.ForeignKey("movies.Movie", on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews",
                             null=True, blank=True)  # null only for old reviews written before sign-up existed
    text = models.TextField()
    score = models.PositiveSmallIntegerField(
        choices=Score.choices, validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.score}/5 for {self.movie.title} by {self.author_name}"

    @property
    def author_name(self):
        return self.user.username if self.user else "Visitor"
