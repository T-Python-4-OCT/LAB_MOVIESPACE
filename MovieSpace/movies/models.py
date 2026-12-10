from django.db import models
from django.conf import settings
from actors.models import Actor


class Movie(models.Model):
    CATEGORIES = [
        (x, x) for x in [
            'Action',
            'Drama',
            'Horror',
            'Comedy',
            'Adventure',
            'Sci-Fi',
            'Thriller',
            'Animation',
            'Crime',
            'Fantasy',
            'Romance'
        ]
    ]
    AGE_RATINGS = [
        (x, x) for x in [
            'G',
            'PG',
            'PG-13',
            'R',
            '12+',
            '16+',
            '18+'
        ]
    ]
    title = models.CharField(max_length=255)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(
        max_length=30,
        choices=CATEGORIES
    )
    age_rating = models.CharField(
        max_length=10,
        choices=AGE_RATINGS
    )
    cast = models.ManyToManyField(
        Actor,
        related_name='movies',
        blank=True
    )
    liked_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='favorite_movies',
        blank=True
    )
    featured_image = models.ImageField(
        upload_to='movies/'
    )

    def __str__(self):
        return self.title


class Review(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviews'
    )
    text = models.TextField()
    score = models.PositiveSmallIntegerField(
        choices=[
            (i, str(i)) for i in range(1, 6)
        ]
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        username = self.user.username if self.user else 'Anonymous'
        return f'{username} - {self.movie.title} - {self.score}/5'


class MovieImage(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='gallery'
    )
    image = models.ImageField(
        upload_to='gallery/'
    )

    def __str__(self):
        return f'{self.movie.title} - Image {self.pk}'
