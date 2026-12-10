
from django.shortcuts import render
from django.db.models import Count, Avg
from movies.models import Movie, Review
from actors.models import Actor


def home(request):

    movies = Movie.objects.annotate(
        average_rating=Avg('reviews__score')
    ).order_by('-release_year')[:3]

    actors = Actor.objects.annotate(
        movie_count=Count('movies')
    ).order_by('-movie_count')[:3]

    reviews = Review.objects.select_related(
        'movie'
    ).order_by('-score', '-created_at')[:4]

    context = {
        'movies': movies,
        'actors': actors,
        'reviews': reviews,
    }

    return render(request, 'main/home.html', context)
