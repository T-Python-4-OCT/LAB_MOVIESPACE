from django.contrib import admin
from .models import Movie,MovieCredit,MovieImage

admin.site.register(Movie)
admin.site.register(MovieCredit)
admin.site.register(MovieImage)