from django.contrib.auth.models import User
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
        ('Thriller', 'Thriller'),
    ]

    AGE_RATING_CHOICES = [
        ('G', 'G'),
        ('PG', 'PG'),
        ('13+', '13+'),
        ('16+', '16+'),
        ('18+', '18+'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    age_rating = models.CharField(max_length=5, choices=AGE_RATING_CHOICES)
    cast = models.ManyToManyField(Actor, related_name='movies', blank=True)
    featured_image = models.ImageField(upload_to='movies/featured/')

    def __str__(self):
        return self.title


class Review(models.Model):
    SCORE_CHOICES = [(i, str(i)) for i in range(1, 6)]

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='reviews')
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=SCORE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.movie.title} - {self.score}/5'


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ImageField(upload_to='movies/gallery/')

    def __str__(self):
        return f'Gallery image for {self.movie.title}'