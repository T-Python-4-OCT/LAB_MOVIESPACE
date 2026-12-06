from django.db import migrations


ACTORS = {
    "Leonardo DiCaprio": "American actor known for intense dramatic roles. He won the Academy Award for Best Actor for The Revenant.",
    "Tom Hardy": "English actor famous for transforming physically for his roles, from Mad Max to Bane.",
    "Joseph Gordon-Levitt": "American actor who started as a child star and grew into leading roles in thrillers and indie films.",
    "Kate Winslet": "English actress celebrated for her period dramas and her Oscar-winning performance in The Reader.",
    "Charlize Theron": "South African-American actress and producer, known for powerful action and dramatic roles.",
    "Christian Bale": "Welsh actor known for extreme physical transformations and for playing Batman.",
    "Heath Ledger": "Australian actor remembered for his legendary performance as the Joker in The Dark Knight.",
    "Michael Caine": "English screen legend with a career spanning more than six decades and over a hundred films.",
    "Cillian Murphy": "Irish actor known for haunting performances and his Oscar-winning lead role in Oppenheimer.",
    "Matthew McConaughey": "American actor who moved from romantic comedies to award-winning dramatic roles.",
    "Anne Hathaway": "American actress who shines in both comedy and drama, and an Academy Award winner.",
    "Jessica Chastain": "American actress and producer known for strong, intelligent characters in science fiction and drama.",
    "Matt Damon": "American actor and screenwriter, star of action franchises and acclaimed dramas.",
    "Meryl Streep": "American actress widely regarded as one of the greatest of her generation, with a record number of Oscar nominations.",
    "Emily Blunt": "English actress who moves easily between comedy, drama, and horror.",
    "John Krasinski": "American actor and director, known for comedy on TV and for directing A Quiet Place.",
    "Vera Farmiga": "American actress best known for her role as paranormal investigator Lorraine Warren.",
    "Patrick Wilson": "American actor and singer, a familiar face in modern horror films.",
    "Johnny Depp": "American actor famous for eccentric characters, who made his film debut in a classic horror movie.",
    "Heather Langenkamp": "American actress best known for playing Nancy Thompson, one of horror's most famous heroines.",
}

MOVIES = [
    {
        "title": "Inception",
        "year": 2010,
        "category": "scifi",
        "age": "13+",
        "image": "inception",
        "description": "A skilled thief who steals secrets from people's dreams is given one last job: to plant an idea in a target's mind instead of stealing one.",
        "cast": ["Leonardo DiCaprio", "Tom Hardy", "Joseph Gordon-Levitt", "Cillian Murphy", "Michael Caine"],
    },
    {
        "title": "The Revenant",
        "year": 2015,
        "category": "drama",
        "age": "18+",
        "image": "the-revenant",
        "description": "Left for dead in the frozen wilderness after a bear attack, a frontiersman fights to survive and seeks revenge.",
        "cast": ["Leonardo DiCaprio", "Tom Hardy"],
    },
    {
        "title": "Titanic",
        "year": 1997,
        "category": "romance",
        "age": "13+",
        "image": "titanic",
        "description": "A young artist and a wealthy young woman fall in love aboard the ill-fated ship on its maiden voyage.",
        "cast": ["Leonardo DiCaprio", "Kate Winslet"],
    },
    {
        "title": "Mad Max: Fury Road",
        "year": 2015,
        "category": "action",
        "age": "16+",
        "image": "mad-max-fury-road",
        "description": "In a desert wasteland, a drifter and a rebel warrior flee a tyrant in a high-speed chase across the desert.",
        "cast": ["Tom Hardy", "Charlize Theron"],
    },
    {
        "title": "The Dark Knight",
        "year": 2008,
        "category": "action",
        "age": "13+",
        "image": "the-dark-knight",
        "description": "Batman faces his greatest test when a chaotic criminal mastermind called the Joker plunges Gotham into anarchy.",
        "cast": ["Christian Bale", "Heath Ledger", "Michael Caine", "Cillian Murphy"],
    },
    {
        "title": "Interstellar",
        "year": 2014,
        "category": "scifi",
        "age": "13+",
        "image": "interstellar",
        "description": "With Earth running out of food, a team of explorers travels through a wormhole in search of a new home for humanity.",
        "cast": ["Matthew McConaughey", "Anne Hathaway", "Jessica Chastain", "Matt Damon", "Michael Caine"],
    },
    {
        "title": "The Martian",
        "year": 2015,
        "category": "scifi",
        "age": "13+",
        "image": "the-martian",
        "description": "An astronaut stranded alone on Mars must use his wits and science to survive until a rescue is possible.",
        "cast": ["Matt Damon", "Jessica Chastain"],
    },
    {
        "title": "The Devil Wears Prada",
        "year": 2006,
        "category": "comedy",
        "age": "PG",
        "image": "the-devil-wears-prada",
        "description": "A recent graduate lands a job as assistant to a powerful and demanding fashion magazine editor.",
        "cast": ["Meryl Streep", "Anne Hathaway", "Emily Blunt"],
    },
    {
        "title": "A Quiet Place",
        "year": 2018,
        "category": "horror",
        "age": "13+",
        "image": "a-quiet-place",
        "description": "A family must live in complete silence to hide from creatures that hunt by sound.",
        "cast": ["Emily Blunt", "John Krasinski"],
    },
    {
        "title": "The Conjuring",
        "year": 2013,
        "category": "horror",
        "age": "16+",
        "image": "the-conjuring",
        "description": "Paranormal investigators help a family terrorized by a dark presence in their isolated farmhouse.",
        "cast": ["Vera Farmiga", "Patrick Wilson"],
    },
    {
        "title": "Oppenheimer",
        "year": 2023,
        "category": "drama",
        "age": "16+",
        "image": "oppenheimer",
        "description": "The story of the physicist who led the project to build the first atomic bomb, and the price he paid for it.",
        "cast": ["Cillian Murphy", "Emily Blunt", "Matt Damon"],
    },
    {
        "title": "A Nightmare on Elm Street",
        "year": 1984,
        "category": "horror",
        "age": "16+",
        "image": "a-nightmare-on-elm-street",
        "description": "A group of teenagers is stalked in their dreams by a killer who can harm them in real life.",
        "cast": ["Johnny Depp", "Heather Langenkamp"],
    },
]


def slug(name):
    return name.lower().replace(" ", "-").replace(":", "")


def add_movies_and_actors(apps, schema_editor):
    Actor = apps.get_model("actors", "Actor")
    Movie = apps.get_model("movies", "Movie")

    actors = {}
    for name, bio in ACTORS.items():
        actor, created = Actor.objects.get_or_create(
            name=name,
            defaults={"bio": bio, "avatar": f"avatars/{slug(name)}.jpg"},
        )
        actors[name] = actor

    for data in MOVIES:
        movie, created = Movie.objects.get_or_create(
            title=data["title"],
            defaults={
                "description": data["description"],
                "release_year": data["year"],
                "category": data["category"],
                "age_rating": data["age"],
                "featured_image": f"movies/{data['image']}.jpg",
            },
        )
        movie.cast.add(*[actors[name] for name in data["cast"]])


def remove_movies_and_actors(apps, schema_editor):
    Actor = apps.get_model("actors", "Actor")
    Movie = apps.get_model("movies", "Movie")
    Movie.objects.filter(title__in=[m["title"] for m in MOVIES]).delete()
    Actor.objects.filter(name__in=ACTORS.keys()).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("movies", "0001_initial"),
        ("actors", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(add_movies_and_actors, remove_movies_and_actors),
    ]
