from django.contrib import admin
from .models import Movie, Review, MovieImage

admin.site.register(Movie)
admin.site.register(Review)
admin.site.register(MovieImage)
