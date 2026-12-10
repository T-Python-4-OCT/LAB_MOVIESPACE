from django.db import models
from django.db.models import Avg
from django.contrib.auth.models import User


class Movie(models.Model):

    class Category(models.TextChoices):
        ACTION = 'action', 'Action'
        COMEDY = 'comedy', 'Comedy'
        HORROR = 'horror', 'Horror'
        DRAMA = 'drama', 'Drama'
        ROMANCE = 'romance', 'Romance'

    class AgeRating(models.TextChoices):
        G = 'G', 'G'
        PG = 'PG', 'PG'
        THIRTEEN = '13+', '13+'
        SIXTEEN = '16+', '16+'
        EIGHTEEN = '18+', '18+'

    title = models.CharField(max_length=200)

    description = models.TextField()

    release_year = models.PositiveSmallIntegerField()

    category = models.CharField(
        max_length=20,
        choices=Category.choices
    )

    age_rating = models.CharField(
        max_length=10,
        choices=AgeRating.choices
    )

    cast = models.ManyToManyField(
        'actors.Actor',
        related_name='movies'
    )

    featured_image = models.ImageField(
        upload_to='movies/'
    )

    # Average Rating
    @property
    def rating_average(self):
        return self.reviews.aggregate(
            average=Avg('score')
        )['average']

    def __str__(self):
        return self.title


class Review(models.Model):

    class Score(models.IntegerChoices):
        ONE = 1, '1'
        TWO = 2, '2'
        THREE = 3, '3'
        FOUR = 4, '4'
        FIVE = 5, '5'

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews',
        null=True
    )

    text = models.TextField(blank=True)

    score = models.PositiveSmallIntegerField(
        choices=Score.choices
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.movie.title} - {self.score}'


class MovieImage(models.Model):

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='gallery'
    )

    image = models.ImageField(
        upload_to='movie_gallery/'
    )

    def __str__(self):
        return f'{self.movie.title} Image'


# Bookmark Model
class Bookmark(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookmarks'
    )

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='bookmarks'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'movie'],
                name='unique_user_movie_bookmark'
            )
        ]

    def __str__(self):
        return f'{self.user.username} - {self.movie.title}'