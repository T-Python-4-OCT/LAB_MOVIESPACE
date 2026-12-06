from django.db import models
from actors.models import Actor

class Movie(models.Model):
    CATEGORIES = [(x, x) for x in ['Action', 'Drama', 'Horror', 'Comedy', 'Adventure', 'Sci-Fi', 'Thriller', 'Animation', 'Crime', 'Fantasy', 'Romance']]
    AGE_RATINGS = [(x, x) for x in ['G', 'PG', 'PG-13', 'R', '12+', '16+', '18+']]

    title = models.CharField(max_length=255)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=30, choices=CATEGORIES)
    age_rating = models.CharField(max_length=10, choices=AGE_RATINGS)
    cast = models.ManyToManyField(Actor, related_name='movies', blank=True)
    featured_image = models.ImageField(upload_to='movies/')

    def __str__(self):
        return self.title
    
class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    created_at = models.DateTimeField(auto_now_add=True)

class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='gallery/')
