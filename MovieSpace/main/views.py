from django.shortcuts import render
from django.db.models import Avg, Count
from django.views.decorators.cache import never_cache
from movies.models import Movie, Review
from actors.models import Actor


@never_cache
def home_view(request):
    movies = Movie.objects.annotate(
        rating=Avg('reviews__score')
    ).order_by('-release_year', '-rating', 'pk')[:5]

    actors = Actor.objects.annotate(
        movie_count=Count('movies')
    ).order_by('-movie_count', 'name')[:6]

    reviews = Review.objects.select_related(
        'movie',
        'user'
    ).order_by('-created_at')[:5]

    return render(request, 'main/home.html', {
        'movies': movies,
        'actors': actors,
        'reviews': reviews
    })