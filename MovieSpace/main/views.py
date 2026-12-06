from django.shortcuts import render
from django.db.models import Count, Avg
from movies.models import Movie, Review
from actors.models import Actor

def home_view(request):
    movies = Movie.objects.annotate(rating=Avg('reviews__score')).order_by('-release_year', 'title')[:6]
    actors = Actor.objects.annotate(movie_count=Count('movies')).order_by('-movie_count', 'name')[:6]
    reviews = Review.objects.select_related('movie').order_by('-created_at')[:5]
    return render(request, 'main/home.html', {'movies': movies, 'actors': actors, 'reviews': reviews})
