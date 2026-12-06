"""Reviews app model.

Review -> a visitor's review of a movie: a score from 1 to 5 and a text.
The score is the visitor's opinion — it has nothing to do with the movie's age rating.
Average scores are always calculated with ORM aggregation (Avg), never stored.
"""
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
    text = models.TextField()
    score = models.PositiveSmallIntegerField(
        choices=Score.choices, validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.score}/5 for {self.movie.title}"
