from django.db import models
from actors.models import Actor
from django.conf import settings
from django.contrib.auth.models import User

class Movie(models.Model):

    CATEGORY_CHOICES = [
        ('Action', 'Action'),
        ('Comedy', 'Comedy'),
        ('Drama', 'Drama'),
        ('Horror', 'Horror'),
        ('Romance', 'Romance'),
        ('Sci-Fi', 'Sci-Fi'),
        ('Thriller', 'Thriller'),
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

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    age_rating = models.CharField(
        max_length=10,
        choices=AGE_RATING_CHOICES
    )

    cast = models.ManyToManyField(Actor, related_name='movies')

    featured_image = models.ImageField(upload_to='movies/')

    def __str__(self):
        return self.title

class Review(models.Model):

    SCORE_CHOICES = [
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    ]

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    text = models.TextField()

    score = models.PositiveSmallIntegerField(
        choices=SCORE_CHOICES
    )
    
    user = models.ForeignKey(
    User,
    on_delete=models.CASCADE,
    related_name='reviews'
  )
    
    user = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='reviews',
    null=True,
    blank=True
)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.movie.title} - {self.score}/5'

class MovieImage(models.Model):

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='gallery'
    )

    image = models.ImageField(upload_to='gallery/')

    def __str__(self):
        return f'{self.movie.title} Gallery Image'