from django.shortcuts import render
from django.db.models import Count, Avg, Q

from MovieSpace.movies.models import Movie, Review
from MovieSpace.actors.models import Actor


# Home Page
def home(request):

    # =====================================
    # Search Movies and Actors
    # =====================================

    search = request.GET.get('search', '').strip()


    # =====================================
    # Hero Posters
    # =====================================

    # Always show the latest 3 added movies
    hero_movies = Movie.objects.order_by('-id')[:3]


    # =====================================
    # Latest Movies
    # =====================================

    movies_queryset = Movie.objects.all()

    # Search by Movie Title or Actor Name
    if search:

        movies_queryset = movies_queryset.filter(
            Q(title__icontains=search) |
            Q(cast__name__icontains=search)
        ).distinct()


    # =====================================
    # Movie Average Rating
    # Order Movies by Release Year
    # =====================================

    movies = movies_queryset.annotate(
        average_rating=Avg('reviews__score'),
        ratings_count=Count('reviews', distinct=True)
    ).order_by('-release_year', '-id')[:12]


    # =====================================
    # Top Actors
    # =====================================

    actors = Actor.objects.annotate(
        movies_count=Count('movies', distinct=True)
    ).order_by(
        '-movies_count', 'name'
    )


    # =====================================
    # Latest Reviews
    # =====================================

    latest_reviews = Review.objects.select_related(
        'movie'
    ).order_by('-created_at')[:4]


    # =====================================
    # Context
    # =====================================

    context = {
        'movies': movies,
        'hero_movies': hero_movies,
        'actors': actors,
        'latest_reviews': latest_reviews,
        'search': search,
    }


    return render(
        request,
        'main/home.html',
        context
    )