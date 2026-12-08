from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse


class Movie(models.Model):
    CATEGORY_CHOICES = [('Action', 'Action'), ('Adventure', 'Adventure'), ('Comedy', 'Comedy'), ('Drama', 'Drama'), ('Fantasy', 'Fantasy'), ('Horror', 'Horror'), ('Sci-Fi', 'Science fiction'), ('Thriller', 'Thriller')]
    AGE_CHOICES = [(code, code) for code in ('G', 'PG', 'PG12', 'PG15', 'R15', 'R18')]
    title = models.CharField(max_length=220)
    description = models.TextField()
    release_year = models.PositiveSmallIntegerField(validators=[MinValueValidator(1888), MaxValueValidator(2100)])
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    age_rating = models.CharField(max_length=10, choices=AGE_CHOICES, blank=True)
    cast = models.ManyToManyField('actors.Actor', related_name='movies', blank=True)
    featured_image = models.ImageField(upload_to='movies/')

    class Meta:
        ordering = ['-release_year', 'title', 'pk']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('movies:detail', args=[self.pk])


class Review(models.Model):
    is_abusive = models.BooleanField(default=False, verbose_name="Marked as abusive")
    # Historical and bundled sample reviews have no recorded author.
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, editable=False,
                               on_delete=models.PROTECT, related_name='movie_reviews')

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    text = models.TextField()
    score = models.PositiveSmallIntegerField(choices=[(n, str(n)) for n in range(1, 6)], validators=[MinValueValidator(1), MaxValueValidator(5)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']
        constraints = [models.CheckConstraint(condition=models.Q(score__gte=1, score__lte=5), name='review_score_1_to_5')]


class MovieImage(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='galleries/')

    class Meta:
        ordering = ['pk']
