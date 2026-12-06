from django.core.management.base import BaseCommand
from actors.models import Actor
from movies.models import Movie, MovieCredit


FILMS = [
    {
        "title": "Inception", "year": 2010, "category": "Sci-Fi", "rating": "PG-13",
        "poster": "https://m.media-amazon.com/images/M/MV5BMjAxMzY3NjcxNF5BMl5BanBnXkFtZTcwNTI5OTM0Mw@@._V1_SX300.jpg",
        "description": "A skilled thief enters dreams to steal secrets, then takes on a dangerous mission to plant an idea in someone's mind.",
        "director": "Christopher Nolan",
        "cast": ["Leonardo DiCaprio", "Joseph Gordon-Levitt", "Elliot Page", "Tom Hardy", "Ken Watanabe", "Marion Cotillard"],
    },
    {
        "title": "Interstellar", "year": 2014, "category": "Sci-Fi", "rating": "PG-13",
        "poster": "https://m.media-amazon.com/images/M/MV5BMjI3MTMyMjgtM2U4Yi00NDE5LTg1NzgtZWMzM2YwM2Y3ZjU2XkEyXkFqcGdeQXVyMTYzMDM0NTU@._V1_.jpg",
        "description": "A team of explorers travels beyond this galaxy to discover whether humanity has a future among the stars.",
        "director": "Christopher Nolan",
        "cast": ["Matthew McConaughey", "Anne Hathaway", "Jessica Chastain", "Michael Caine", "Timothée Chalamet", "Mackenzie Foy"],
    },
    {
        "title": "The Dark Knight", "year": 2008, "category": "Crime", "rating": "PG-13",
        "poster": "https://m.media-amazon.com/images/M/MV5BMTMxNTMwODM0NF5BMl5BanBnXkFtZTcwODAyMTk2Mw@@._V1_SX300.jpg",
        "description": "Batman, Lieutenant Gordon, and Harvey Dent try to protect Gotham as the Joker spreads chaos through the city.",
        "director": "Christopher Nolan",
        "cast": ["Christian Bale", "Heath Ledger", "Aaron Eckhart", "Michael Caine", "Gary Oldman", "Morgan Freeman"],
    },
    {
        "title": "Joker", "year": 2019, "category": "Drama", "rating": "18+",
        "poster": "https://m.media-amazon.com/images/M/MV5BNGVjNWI4ZGUtNzE0MS00YTJmLWE0ZDctN2ZiYTk2YmI3NTYyXkEyXkFqcGdeQXVyMTkxNjUyNQ@@._V1_.jpg",
        "description": "In 1980s Gotham, a struggling comedian faces rejection and isolation as his life spirals into chaos.",
        "director": "Todd Phillips",
        "cast": ["Joaquin Phoenix", "Robert De Niro", "Zazie Beetz", "Frances Conroy"],
    },
    {
        "title": "Parasite", "year": 2019, "category": "Thriller", "rating": "16+",
        "poster": "https://m.media-amazon.com/images/M/MV5BYWZjMjk3ZTItODQ2ZC00NTY5LWE0ZDYtZTI3MjcwN2Q5NTVkXkEyXkFqcGdeQXVyODk4OTc3MTY@._V1_.jpg",
        "description": "A poor family gradually enters the lives of a wealthy household, with unexpected consequences for both families.",
        "director": "Bong Joon Ho",
        "cast": ["Song Kang-ho", "Lee Sun-kyun", "Cho Yeo-jeong", "Choi Woo-shik", "Park So-dam"],
    },
    {
        "title": "Django Unchained", "year": 2012, "category": "Western", "rating": "18+",
        "poster": "https://m.media-amazon.com/images/M/MV5BMjIyNTQ5NjQ1OV5BMl5BanBnXkFtZTcwODg1MDU4OA@@._V1_SX300.jpg",
        "description": "A freed man joins a bounty hunter on a journey to rescue his wife from a Mississippi plantation owner.",
        "director": "Quentin Tarantino",
        "cast": ["Jamie Foxx", "Christoph Waltz", "Leonardo DiCaprio", "Kerry Washington", "Samuel L. Jackson"],
    },
]


class Command(BaseCommand):
    help = "Add six MovieSpace films, their cast, directors, and IMDb poster URLs."

    def handle(self, *args, **options):
        for item in FILMS:
            movie, _ = Movie.objects.update_or_create(
                title=item["title"],
                defaults={
                    "description": item["description"],
                    "release_year": item["year"],
                    "category": item["category"],
                    "age_rating": item["rating"],
                    "poster_url": item["poster"],
                },
            )
            cast_members = []
            for name in item["cast"]:
                actor, _ = Actor.objects.get_or_create(name=name)
                cast_members.append(actor)
            movie.cast.set(cast_members)
            movie.credits.filter(role="Director").delete()
            MovieCredit.objects.create(
                movie=movie, person_name=item["director"], role="Director"
            )
            self.stdout.write(self.style.SUCCESS(f"Added {movie.title}"))

