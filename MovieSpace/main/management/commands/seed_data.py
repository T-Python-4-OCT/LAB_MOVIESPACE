from pathlib import Path

from django.contrib.auth.models import Group, User
from django.core.files import File
from django.core.management.base import BaseCommand

from accounts.models import Profile
from actors.models import Actor
from movies.models import Movie, MovieImage, Review

ASSETS = Path(__file__).resolve().parents[2] / "seed_assets"

ACTORS = {
    "Leonardo DiCaprio": "American actor and producer known for Inception, Django Unchained and The Wolf of Wall Street. "
                         "He won the Academy Award for Best Actor for The Revenant.",
    "Joseph Gordon-Levitt": "American actor who started as a child actor on 3rd Rock from the Sun and went on to star in "
                            "(500) Days of Summer, Inception and Looper.",
    "Tom Hardy": "English actor famous for intense, physical roles in Inception, Mad Max: Fury Road, The Revenant and Venom.",
    "Michael Caine": "English actor with a career of more than six decades and two Academy Awards. "
                     "He is a regular in Christopher Nolan's films.",
    "Christian Bale": "English actor known for dramatic physical transformations. He played Batman in the Dark Knight "
                      "trilogy and won an Academy Award for The Fighter.",
    "Heath Ledger": "Australian actor whose unforgettable performance as the Joker in The Dark Knight earned him "
                    "a posthumous Academy Award.",
    "Matthew McConaughey": "American actor who won the Academy Award for Dallas Buyers Club and led Christopher Nolan's "
                           "space epic Interstellar.",
    "Anne Hathaway": "American actress known for The Princess Diaries, The Devil Wears Prada and Interstellar. "
                     "She won an Academy Award for Les Misérables.",
    "Charlize Theron": "South African-American actress and producer. She won an Academy Award for Monster and played "
                       "the fierce Imperator Furiosa in Mad Max: Fury Road.",
    "Tim Robbins": "American actor and director best known as Andy Dufresne in The Shawshank Redemption. "
                   "He won an Academy Award for Mystic River.",
    "Morgan Freeman": "American actor famous for his calm, iconic voice. He played Red in The Shawshank Redemption "
                      "and won an Academy Award for Million Dollar Baby.",
    "Joaquin Phoenix": "American actor known for Gladiator, Walk the Line and Her. He won the Academy Award for Best Actor "
                       "for his haunting performance in Joker.",
    "Daniel Kaluuya": "British actor who broke through in Get Out and won an Academy Award for Judas and the Black Messiah.",
    "Allison Williams": "American actress known for the TV series Girls and her chilling turn as Rose in Get Out.",
    "Margot Robbie": "Australian actress and producer known for The Wolf of Wall Street, I, Tonya and Barbie.",
    "Jonah Hill": "American actor and filmmaker known for Superbad and Moneyball. He earned an Academy Award "
                  "nomination for The Wolf of Wall Street.",
    "Keanu Reeves": "Canadian actor famous for playing Neo in The Matrix films and the action hero John Wick.",
    "Laurence Fishburne": "American actor known for his commanding presence as Morpheus in The Matrix and for "
                          "Boyz n the Hood.",
    "Carrie-Anne Moss": "Canadian actress best known as Trinity in The Matrix films and for Memento.",
}

MOVIES = [
    ("inception", "Inception", 2010, "sci-fi", "PG-13", "Qwe6qXFTdgc",
     ["Leonardo DiCaprio", "Joseph Gordon-Levitt", "Tom Hardy", "Michael Caine"],
     "A thief who steals secrets from people's dreams is offered one last job: instead of stealing an idea, "
     "he must plant one deep inside a target's mind."),
    ("the-dark-knight", "The Dark Knight", 2008, "action", "PG-13", "TQfATDZY5Y4",
     ["Christian Bale", "Heath Ledger", "Michael Caine"],
     "Batman faces his greatest test when the Joker, a criminal mastermind who wants to watch the world burn, "
     "pushes Gotham City into chaos."),
    ("interstellar", "Interstellar", 2014, "sci-fi", "PG-13", "zSWdZVtXT7E",
     ["Matthew McConaughey", "Anne Hathaway", "Michael Caine"],
     "With Earth running out of food, a former pilot leads a team of explorers through a wormhole "
     "to search for a new home for humanity."),
    ("the-revenant", "The Revenant", 2015, "drama", "16+", "LoebZZ8K5N0",
     ["Leonardo DiCaprio", "Tom Hardy"],
     "Left for dead after a bear attack in the 1820s American wilderness, a frontiersman fights to survive "
     "the brutal winter and find the man who betrayed him."),
    ("mad-max-fury-road", "Mad Max: Fury Road", 2015, "action", "16+", "hEJnMQG9ev8",
     ["Tom Hardy", "Charlize Theron"],
     "In a desert wasteland, Max teams up with the rebel Imperator Furiosa to escape a tyrant "
     "in a non-stop chase across the sand."),
    ("the-shawshank-redemption", "The Shawshank Redemption", 1994, "drama", "16+", "PLl99DlL6b4",
     ["Tim Robbins", "Morgan Freeman"],
     "A banker sentenced to life in Shawshank prison for a crime he did not commit forms a deep friendship "
     "with a fellow inmate and holds on to hope over two decades."),
    ("joker", "Joker", 2019, "thriller", "18+", "zAGVQLHvwOY",
     ["Joaquin Phoenix"],
     "In Gotham City, a struggling comedian ignored by society slowly turns into the criminal "
     "known as the Joker."),
    ("get-out", "Get Out", 2017, "horror", "16+", "sRfnevzM9kQ",
     ["Daniel Kaluuya", "Allison Williams"],
     "A young man visits his girlfriend's family estate for the weekend, where their strange "
     "friendliness hides something terrifying."),
    ("the-wolf-of-wall-street", "The Wolf of Wall Street", 2013, "comedy", "18+", "iszwuX1AK6A",
     ["Leonardo DiCaprio", "Margot Robbie", "Jonah Hill"],
     "The wild true story of stockbroker Jordan Belfort, from his rise to a life of huge wealth "
     "to his fall involving crime and corruption."),
    ("the-matrix", "The Matrix", 1999, "sci-fi", "16+", "tGgCqGm_6Hs",
     ["Keanu Reeves", "Laurence Fishburne", "Carrie-Anne Moss"],
     "A computer hacker learns that the world he lives in is a simulation, and joins a rebellion "
     "against the machines that control it."),
]

IMDB = {
    "the-shawshank-redemption": ("tt0111161", "9.3"),
    "the-dark-knight": ("tt0468569", "9.1"),
    "inception": ("tt1375666", "8.8"),
    "interstellar": ("tt0816692", "8.7"),
    "the-matrix": ("tt0133093", "8.7"),
    "joker": ("tt7286456", "8.3"),
    "the-wolf-of-wall-street": ("tt0993846", "8.2"),
    "mad-max-fury-road": ("tt1392190", "8.1"),
    "the-revenant": ("tt1663202", "8.0"),
    "get-out": ("tt5052448", "7.8"),
}

REVIEWERS = ["ahmed", "omar", "faisal", "abdullah", "khalid"]
REVIEWER_PASSWORD = "MovieSpace2026"
TEAM = {
    "yousef": ("Editors", "Riyadh", "action", "I keep the movie and actor pages up to date."),
    "nasser": ("Moderators", "Jeddah", "drama", "I keep the reviews friendly and on topic."),
}
REVIEWER_PROFILES = {
    "ahmed": ("Riyadh", "drama", "Big fan of slow, emotional dramas and great endings."),
    "omar": ("Jeddah", "sci-fi", "Space, time travel and anything by Christopher Nolan."),
    "faisal": ("Dammam", "action", "If there is a car chase, I am watching it."),
    "abdullah": ("Makkah", "thriller", "I love a twist I did not see coming."),
    "khalid": ("Madinah", "comedy", "Movie nights with friends and a lot of popcorn."),
}

REVIEWS = [
    ("the-shawshank-redemption", 5, "Hope is a good thing, maybe the best of things. A perfect film from start to finish."),
    ("the-shawshank-redemption", 5, "Morgan Freeman's narration alone makes it unforgettable. The ending is pure joy."),
    ("the-shawshank-redemption", 5, "I have watched it a dozen times and it still gets me every single time."),
    ("the-shawshank-redemption", 4, "Slow in places, but the payoff is one of the most satisfying in cinema."),
    ("the-dark-knight", 5, "Heath Ledger's Joker is one of the greatest villains ever put on screen. A masterpiece."),
    ("the-dark-knight", 5, "Dark, smart and thrilling from start to finish. Still the best superhero movie."),
    ("the-dark-knight", 4, "Brilliant first two hours. The last act feels a little rushed, but what a ride."),
    ("inception", 5, "Mind-bending story with incredible visuals. I noticed something new on my second watch."),
    ("inception", 4, "Amazing ideas and a great score. The plot needs your full attention, but it's worth it."),
    ("inception", 5, "That spinning top at the end still starts arguments in my family."),
    ("inception", 4, "Clever and stylish, even if the rules get explained a lot."),
    ("interstellar", 5, "Beautiful, emotional and huge in scale. The docking scene had me holding my breath."),
    ("interstellar", 4, "The science is fascinating and the music is incredible. A bit long, though."),
    ("interstellar", 4, "The father and daughter story hit me harder than any of the space scenes."),
    ("the-matrix", 5, "Changed action movies forever. The bullet-time scenes still look amazing."),
    ("the-matrix", 4, "Cool ideas and iconic fights. Some of the effects show their age now."),
    ("the-matrix", 4, "Red pill or blue pill? Still one of the smartest action films out there."),
    ("joker", 5, "Joaquin Phoenix gives a performance you will never forget. Dark and powerful."),
    ("joker", 4, "Uncomfortable to watch, which is exactly the point. The score is haunting."),
    ("joker", 3, "Great acting, but the story is heavy and slow. Not one I'll rewatch soon."),
    ("the-wolf-of-wall-street", 4, "Outrageous, hilarious and three hours that fly by. DiCaprio is on fire."),
    ("the-wolf-of-wall-street", 5, "The Lemmon 714 scene is one of the funniest things I have ever seen."),
    ("the-wolf-of-wall-street", 3, "Very entertaining, but way too long and over the top."),
    ("mad-max-fury-road", 5, "Two hours of pure adrenaline. The practical stunts are unbelievable."),
    ("mad-max-fury-road", 4, "Furiosa steals the movie. Light on story, heavy on spectacle."),
    ("mad-max-fury-road", 3, "Looks incredible, but it is basically one long chase."),
    ("the-revenant", 4, "Brutal and beautiful. You can feel the cold in every frame."),
    ("the-revenant", 4, "The bear scene is terrifying. DiCaprio finally earned that Oscar."),
    ("the-revenant", 3, "Stunning photography, but slow and very hard to sit through."),
    ("get-out", 4, "Smart, funny and truly unsettling. Every detail matters on a second watch."),
    ("get-out", 4, "The tea cup scene lives in my head rent free."),
    ("get-out", 3, "Clever idea and a great lead, but more creepy than scary for me."),
]


def slug(text):
    return text.lower().replace("é", "e").replace(" ", "-")


def attach(field, path):
    with open(path, "rb") as handle:
        field.save(path.name, File(handle), save=False)


class Command(BaseCommand):
    help = "Seed MovieSpace with real movies, actors, trailers, reviews and images."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete all movies and actors first.")

    def handle(self, *args, **options):
        if options["reset"]:
            for item in MovieImage.objects.all():
                item.image.delete(save=False)
            for movie in Movie.objects.all():
                movie.featured_image.delete(save=False)
            for actor in Actor.objects.all():
                actor.avatar.delete(save=False)
            Movie.objects.all().delete()
            Actor.objects.all().delete()
            self.stdout.write("Deleted existing movies and actors.")
        elif Movie.objects.exists():
            self.stdout.write(self.style.WARNING("Movies already exist. Use --reset to start over."))
            return

        actors = {}
        for name, bio in ACTORS.items():
            actor = Actor(name=name, bio=bio)
            attach(actor.avatar, ASSETS / "actors" / f"{slug(name)}.jpg")
            actor.save()
            actors[name] = actor

        movies = {}
        stills = 0
        for key, title, year, category, age_rating, trailer, cast, description in MOVIES:
            movie = Movie(title=title, description=description, release_year=year, category=category,
                          age_rating=age_rating, trailer_url=f"https://www.youtube.com/watch?v={trailer}")
            movie.imdb_id, movie.imdb_rating = IMDB.get(key, ("", None))
            attach(movie.featured_image, ASSETS / "posters" / f"{key}.jpg")
            movie.save()
            movie.cast.set([actors[name] for name in cast])
            for path in sorted((ASSETS / "stills").glob(f"{key}-[0-9].jpg")):
                image = MovieImage(movie=movie)
                attach(image.image, path)
                image.save()
                stills += 1
            movies[key] = movie

        reviewers = []
        for username in REVIEWERS:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password(REVIEWER_PASSWORD)
                user.save()
            city, category, bio = REVIEWER_PROFILES[username]
            Profile.objects.update_or_create(user=user, defaults={"city": city, "favorite_category": category, "bio": bio})
            reviewers.append(user)

        for username, (group_name, city, category, bio) in TEAM.items():
            user, created = User.objects.get_or_create(username=username, defaults={"is_staff": True})
            if created:
                user.set_password(REVIEWER_PASSWORD)
                user.save()
            user.groups.add(Group.objects.get(name=group_name))
            Profile.objects.update_or_create(user=user, defaults={"city": city, "favorite_category": category, "bio": bio})

        for index, (key, score, text) in enumerate(REVIEWS):
            Review.objects.create(movie=movies[key], user=reviewers[index % len(reviewers)], score=score, text=text)

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(actors)} actors, {len(movies)} movies, {len(REVIEWS)} reviews and {stills} gallery images."
        ))
