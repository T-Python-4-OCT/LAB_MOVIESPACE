from django.conf import settings
from django.db import models
from actors.models import Actor


class Movie(models.Model):
    CATEGORY_CHOICES = [
        ('Action', 'Action'),
        ('Comedy', 'Comedy'),
        ('Drama', 'Drama'),
        ('Horror', 'Horror'),
        ('Sci-Fi', 'Sci-Fi'),
        ('Romance', 'Romance'),
        ('Animation', 'Animation'),
    ]

    AGE_RATING_CHOICES = [
        ('G', 'G'),
        ('PG', 'PG'),
        ('PG-13', 'PG-13'),
        ('16+', '16+'),
        ('18+', '18+'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    age_rating = models.CharField(max_length=10, choices=AGE_RATING_CHOICES)
    cast = models.ManyToManyField(Actor, related_name='movies', blank=True)
    featured_image = models.ImageField(upload_to='movies/')

    def __str__(self):
        return self.title


class Review(models.Model):
    SCORE_CHOICES = [
        (1, '1'),
        (2, '2'),
        (3, '3'),
        (4, '4'),
        (5, '5'),
    ]

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    # null=True: reviews written before accounts existed have no user
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='reviews', null=True, blank=True)
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=SCORE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.movie.title} - {self.score}/5'


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='movies/gallery/')

    def __str__(self):
        return f'Image for {self.movie.title}'
