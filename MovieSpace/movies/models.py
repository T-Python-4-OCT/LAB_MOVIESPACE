from django.db import models
from django.conf import settings

# Create your models here.

class Movie(models.Model):

    Category_Choices = [
        ('Action', 'Action'),
        ('Comedy','Comdey'),
        ('Drama', 'Drama'),
        ('Horror', 'Horror'),
        ('Romance', 'Romance'),
        ('Sci-Fi', 'Sci-Fi'),
        ('Thriller', 'Thriller'),
        ('Adventure', 'Adventure'),
        ('Animation', 'Animation'),
        ('Documentary', 'Documentary'),
    ]

    Age_Rating_Choices = [
        ('G', 'G'),
        ('PG', 'PG'),
        ('PG-13', 'PG-13'),
        ('16+', '16+'),
        ('18+', '18+'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=50, choices=Category_Choices)
    age_rating = models.CharField(max_length=10, choices=Age_Rating_Choices)
    cast = models.ManyToManyField('actors.Actor', related_name='movies')
    feature_image = models.ImageField(upload_to='movies/')

    def __str__(self):
        return self.title

class Bookmark(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookmarks'
    )

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='bookmarked_by'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'movie'],
                name='unique_user_movie_bookmark'
            )
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.movie.title}"


class Review(models.Model):
    Score_Choices = [
        (1, '1 Star'),
        (2, '2 Star'),
        (3, '3 Star'),
        (4, '4 Star'),
        (5, '5 Star'),
    ]

    user = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='movie_reviews'
)
    # Relate Movie with Review
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    
    # The text of the review
    text = models.TextField()
    
    # The Score of the review 1-5
    score = models.PositiveSmallIntegerField(choices=Score_Choices)
    
    # Date Added Review
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.movie.title} - {self.score}/5"
    
class MovieImage(models.Model):

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ImageField(upload_to='movies/gallery')

    def __str__(self):
        return f"{self.movie.title} - Gallery Image"