from django.shortcuts import render
from django.db.models import Count, Avg
from movies.models import Movie, Review
from actors.models import Actor


def home(request):
    recent = list(
        Movie.objects.annotate(avg_rating=Avg('reviews__score'))
        .order_by('-release_year', '-id')[:10]
    )

    marquee_movies = recent
    while recent and len(marquee_movies) < 8:
        marquee_movies = marquee_movies + recent

    top_actors = Actor.objects.annotate(
        num_movies=Count('movies')
    ).order_by('-num_movies', 'name')[:5]
    latest_reviews = Review.objects.select_related('movie', 'user').order_by('-created_at')[:5]

    return render(request, 'main/home.html', {
        'marquee_movies': marquee_movies,
        'top_actors': top_actors,
        'latest_reviews': latest_reviews,
    })