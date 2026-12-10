from django.db import models
from actors.models import Actor
from django.contrib.auth.models import User

class Movie(models.Model):

    class CategoryChoices(models.TextChoices):
        ACTION = 'Action', 'Action'
        HORROR = 'Horror', 'Horror'
        COMEDY = 'Comedy', 'Comedy'
        DRAMA = 'Drama', 'Drama'
        SCI_FI = 'Sci-Fi', 'Sci-Fi'

    class AgeRatingChoices(models.TextChoices):
        G = 'G', 'G'
        PG = 'PG', 'PG'
        PG13 = '13+', '13+'
        PG16 = '16+', '16+'
        PG18 = '18+', '18+'

    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=50, choices=CategoryChoices.choices)
    age_rating = models.CharField(max_length=10, choices=AgeRatingChoices.choices)
    cast = models.ManyToManyField(Actor, related_name='movies')
    featured_image = models.ImageField(upload_to='movies/')

    def __str__(self):
        return self.title


class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    text = models.TextField()
    score = models.PositiveSmallIntegerField(
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.movie.title

class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='gallery/')

    def __str__(self):
        return self.movie.title