from django.shortcuts import render
from django.db.models import Count, Avg

from MovieSpace.movies.models import Movie, Review
from MovieSpace.actors.models import Actor


# Home Page
def home(request):

    # Latest Movies with Average Rating
    movies = Movie.objects.annotate(
        average_rating=Avg('reviews__score'),
        ratings_count=Count('reviews')
    ).order_by('-id')[:12]


    # All Actors Ordered by Number of Movies
    actors = Actor.objects.annotate(
        movies_count=Count('movies', distinct=True)
    ).order_by(
        '-movies_count', 'name'
    )


    # Latest Reviews
    latest_reviews = Review.objects.select_related(
        'movie'
    ).order_by('-created_at')[:4]


    return render(request, 'main/home.html', {
        'movies': movies,
        'actors': actors,
        'latest_reviews': latest_reviews
    })