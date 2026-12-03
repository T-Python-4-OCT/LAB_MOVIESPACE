from django.shortcuts import render,redirect
from .models import Movie
from .form import MovieForm

def all_movies(request):

    movies = Movie.objects.all()

    search = request.GET.get('search')

    if search:
        movies = movies.filter(title__icontains=search)

    category = request.GET.get('category')

    if category:
        movies = movies.filter(category=category)

    age_rating = request.GET.get('age_rating')

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    context = {
        'movies': movies,
        'categories': Movie.CATEGORY_CHOICES,
        'age_ratings': Movie.AGE_RATING_CHOICES,
        'search': search,
        'selected_category': category,
        'selected_age_rating': age_rating,
    }

    return render(request, 'movies/all_movies.html', context)

def add_movie(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('all_movies')

    else:
        form = MovieForm()

    return render(request, 'movies/add_movie.html', {
        'form': form
    })