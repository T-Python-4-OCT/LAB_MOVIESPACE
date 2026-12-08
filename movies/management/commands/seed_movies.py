import re
import unicodedata
from django.conf import settings
from django.core.management.base import BaseCommand
from actors.models import Actor
from movies.models import Movie, MovieCredit, MovieImage

ACTOR_IMAGES = {
    "Leonardo DiCaprio": "https://upload.wikimedia.org/wikipedia/commons/1/12/Leonardo_DiCaprio_crop_%28cropped%29.jpg",
    "Joseph Gordon-Levitt": "https://m.media-amazon.com/images/M/MV5BMjEwNDU4NDYxN15BMl5BanBnXkFtZTcwMjYxNzU0Nw%40%40._V1_FMjpg_UY2048_.jpg",
    "Tom Hardy": "https://m.media-amazon.com/images/M/MV5BMTc4NzU1NjEwMF5BMl5BanBnXkFtZTgwNzEwNTI3NzE%40._V1_.jpg",
    "Matthew McConaughey": "https://image.tmdb.org/t/p/w600_and_h900_bestv2/rUxLWWCDUF8RnDaocSqrVDJ2MS1.jpg",
    "Christian Bale": "https://image.tmdb.org/t/p/original/7Pxez9J8fuPd2Mn9kex13YALrCQ.jpg",
    "Michael Caine": "https://image.tmdb.org/t/p/original/bVZRMlpjTAO2pJK6v90buFgVbSW.jpg",
    "Joaquin Phoenix": "https://upload.wikimedia.org/wikipedia/commons/0/06/Joaquin_Phoenix-2196_%28cropped%29.jpg",
    "Jamie Foxx": "https://www.nbc.com/sites/nbcblog/files/styles/scale_862/public/2024/12/gettyimages-1466518646.jpg",
    "Marion Cotillard": "https://files.fairu.app/97617745-6b9a-47e0-96d9-a7c406fbfd94/marion-cotillard-photo-678f7d15d778a.jpg?quality=90&width=2560",
    "Timothée Chalamet": "https://images.vocus.cc/cbe453d9-3959-4755-9619-f4639bacf3c8.jpg",
    "Gary Oldman": "https://i.pinimg.com/originals/58/a3/88/58a38838f983f1117d4a3b80c88f035d.jpg",
    "Morgan Freeman": "https://public-assets-pressexpress.s3.amazonaws.com/assets/releases/docimages/25ff3ef1/MorganFreemanLionessannouncementDraft_html_669f10a0be55a27f.jpg",
    "Robert De Niro": "https://media.cntraveller.com/photos/611bebb536358776d9492631/4%3A3/w_2664%2Ch_1998%2Cc_limit/robert-nov19-brigitte-lacombe.jpg",
    "Elliot Page": "https://media.vanityfair.com/photos/6479fbdfbafc6505d771212e/1:1/w_1200,h_1200,c_limit/1439474379",
    "Ken Watanabe": "https://www.crank-in.net/img/db/1179902_1200.jpg",
    "Anne Hathaway": "https://image.tmdb.org/t/p/original/gLPEzDWI9vC0KfjcaRLpYX9cRRf.jpg",
    "Jessica Chastain": "https://image.tmdb.org/t/p/original/hOD77nuPckNruY7CFjLJ6uIfyuf.jpg",
    "Mackenzie Foy": "https://files.fairu.app/97636ded-898c-4f3d-8f4d-5bf1ca09cdae/mackenzie-foy-photo-678f7ee874f7d.jpg?quality=90&width=1200",
    "Heath Ledger": "https://images.entertainment.ie/person/p2z2bURSg7nuMsN9P2s61e2RvNz.jpg",
    "Aaron Eckhart": "https://m.media-amazon.com/images/M/MV5BMTc4MTAyNzMzNF5BMl5BanBnXkFtZTcwMzQ5MzQzMg%40%40._V1_UY1200_CR114,0,630,1200_AL_.jpg",
    "Zazie Beetz": "https://media.gq.com/photos/5ac69ad86fc4884c0c591b7f/master/w_1200,c_limit/180403-Zazie-Beetz0311.jpg",
    "Frances Conroy": "https://commons.wikimedia.org/wiki/Special:FilePath/Frances_Conroy_1_crop.JPG",
    "Song Kang-ho": "https://br.web.img3.acsta.net/pictures/19/10/21/17/26/5135826.jpg",
    "Lee Sun-kyun": "https://newsimg.koreatimes.co.kr/2023/12/27/8d07a035-01ea-4290-8e63-f6383587362a.jpg?w=728",
    "Cho Yeo-jeong": "https://static.wixstatic.com/media/4a066a_8ed8ac20f3034623a8ce16ddc37e6c41~mv2.jpg/v1/fill/w_1101,h_1101,al_c/4a066a_8ed8ac20f3034623a8ce16ddc37e6c41~mv2.jpg",
    "Choi Woo-shik": "https://entertainimg.kbsmedia.co.kr/cms/uploads/PERSON_20231113111424_b704166071818eba86c664ec79c5c38f.jpg",
    "Park So-dam": "https://image.tmdb.org/t/p/w600_and_h900_bestv2/fGVOikpvivopeATDy6ZzLdKYXDu.jpg",
    "Christoph Waltz": "https://media.press.amazonmgmstudios.com/userfiles/files/Bios/Consultant_The/Season_1/Christoph_Waltz_Headshot_4222_thumb.JPG",
    "Kerry Washington": "https://osn-artwork.anghcdn.co/crew_profile_2354/crew_artwork_h50ibjjpR9lF566PHoV7u7CuWGY.jpg?width=1280",
    "Samuel L. Jackson": "https://image.tmdb.org/t/p/original/g7A8aHOOj8VFrJbJoH95csIPjsy.jpg",
    "Keanu Reeves": "https://xml-epgservice.cdnvideo.ru/EPGService/hs/xmldata/852f4b92-cae5-463e-aad6-cd8844c5a49/perspic/7365?height=800&width=600",
    "Laurence Fishburne": "https://image.tmdb.org/t/p/original/iwx7h0AfWMm9K4sMmhru3ShSra.jpg",
    "Carrie-Anne Moss": "https://is1-ssl.mzstatic.com/image/thumb/a69YkeRpEbJ-HcfEXZg34g/450x450ve.webp",
    "Hugo Weaving": "https://image.tmdb.org/t/p/original/kkkZx3qoLA8oilMSCGT4soDqXPu.jpg",
    "Joe Pantoliano": "https://media.vanityfair.com/photos/5ead97a2c135d48f5b120954/master/pass/joe-pantoliano.jpg",
    "Marlon Brando": "https://image.tmdb.org/t/p/original/vklkhX4QlRKnEG8ylhWzoBdcuev.jpg",
    "Al Pacino": "https://ca-times.brightspotcdn.com/dims4/default/a469c24/2147483647/strip/true/crop/2048x1152%2B0%2B107/resize/1200x675%21/quality/75/?url=https%3A%2F%2Fcalifornia-times-brightspot.s3.amazonaws.com%2F48%2Ff9%2F323abcf91726d4bfc01ac2aed81e%2F2367517-ca-1113-al-pacino-04-rrd-jpg-20150114",
    "Diane Keaton": "https://images4.cinefil.com/stars/1126718.webp",
    "James Caan": "https://static.independent.co.uk/2022/07/08/15/GettyImages-104079221.jpg",
    "Robert Duvall": "https://m.media-amazon.com/images/M/MV5BMTk5MTkyMjc3N15BMl5BanBnXkFtZTgwNDYxMTg5MzE%40._V1_FMjpg_UX1000_.jpg",
}


MOVIE_GALLERY = {
    "Inception": [
        ("Cobb meets a client in a Paris café", "inception-scene-1.jpg"),
        ("Cobb enters a tense dream sequence", "inception-scene-2.jpg"),
        ("Cobb and Mal share a difficult conversation", "inception-scene-3.jpg"),
        ("The team prepares for the flight", "inception-scene-4.jpg"),
        ("Cobb, Arthur, and Saito meet above the city", "inception-scene-5.jpg"),
        ("Paris folds into the dream", "inception-scene-6.jpg"),
    ],
    "Interstellar": [
        ("Cooper pilots the Ranger", "interstellar-scene-1.jpg"),
        ("Cooper says goodbye to Murph", "interstellar-scene-2.jpg"),
        ("Cooper and Murph meet in the cornfield", "interstellar-scene-3.jpg"),
        ("Murph stands among the corn rows", "interstellar-scene-4.jpg"),
        ("A wave rises on Miller's planet", "interstellar-scene-5.jpg"),
        ("The Ranger approaches the Endurance", "interstellar-scene-6.jpg"),
    ],
    "The Dark Knight": [
        ("Batman confronts the Joker", "the-dark-knight-scene-1.jpg"),
        ("Batman races through Gotham on the Batpod", "the-dark-knight-scene-2.jpg"),
        ("Batman meets Gordon and Dent on the rooftop", "the-dark-knight-scene-3.jpg"),
        ("Harvey Dent becomes Two-Face", "the-dark-knight-scene-4.jpg"),
        ("The Joker's opening bank heist", "the-dark-knight-scene-5.jpg"),
        ("The Joker negotiates with Gotham's crime bosses", "the-dark-knight-scene-6.jpg"),
    ],
    "Joker": [
        ("Arthur rides the subway", "joker-scene-1.jpg"),
        ("Arthur dances down the stairs", "joker-scene-2.jpg"),
        ("Arthur appears on the Murray Franklin show", "joker-scene-3.jpg"),
        ("Arthur rides alone on the bus", "joker-scene-4.jpg"),
        ("Arthur cares for his mother Penny", "joker-scene-5.jpg"),
        ("Gotham's crowd carries the Joker", "joker-scene-6.jpg"),
    ],
    "Parasite": [
        ("The Kim family folds pizza boxes", "parasite-scene-1.jpg"),
        ("Ki-taek hides beneath the Park family's table", "parasite-scene-2.jpg"),
        ("The Park family enjoys an evening on the lawn", "parasite-scene-3.jpg"),
        ("The storm gathers outside the Park home", "parasite-scene-4.jpg"),
        ("Guests gather for the garden party", "parasite-scene-5.jpg"),
        ("The Kim family settles into the living room", "parasite-scene-6.jpg"),
    ],
    "Django Unchained": [
        ("Candie and Stephen meet at the dinner table", "django-unchained-scene-1.jpg"),
        ("Django and Schultz walk through town", "django-unchained-scene-2.jpg"),
        ("Django and Schultz ride toward the plantation", "django-unchained-scene-3.jpg"),
        ("Django and Schultz meet at the saloon", "django-unchained-scene-4.jpg"),
        ("Broomhilda waits at the plantation", "django-unchained-scene-5.jpg"),
        ("Stephen questions Broomhilda by candlelight", "django-unchained-scene-6.jpg"),
    ],
}

REMOTE_MOVIE_GALLERY = {
    "The Matrix": [
        ("Morpheus makes a call", "https://m.media-amazon.com/images/M/MV5BM2VlNGY5OGMtZDk1Ni00ZDQ1LTkxMjItZDYyNjUyOTg1ZjljXkEyXkFqcGc%40._V1_.jpg"),
        ("Agents interrogate Morpheus", "https://m.media-amazon.com/images/M/MV5BOGVlOTNiZDktZjNiYi00ZjgwLTliOWYtNjQ0YzFlZTY5ZWViXkEyXkFqcGc%40._V1_QL75_UX1066_.jpg"),
        ("Neo reaches for a phone", "https://screenmusings.org/movie/blu-ray/The-Matrix/images/The-Matrix-093.jpg"),
        ("The interrogation room", "https://ilarge.lisimg.com/image/5679001/740full-the-matrix-screenshot.jpg"),
        ("Neo faces danger in the car", "https://kalafudra.com/wp-content/uploads/2021/11/thematrix2.jpg"),
        ("Trinity stands in a phone booth", "https://i.pinimg.com/originals/7d/ba/11/7dba116ecabed2733d9ab536342c8a8a.jpg"),
    ],
    "The Godfather": [
        ("Bonasera asks Don Corleone for justice", "https://m.media-amazon.com/images/M/MV5BODUxZGZhY2UtZTE4Yy00OWY1LWJiZmQtYjFjMGRhMmM2MDU1XkEyXkFqcGc%40._V1_.jpg"),
        ("Michael Corleone in shadow", "https://m.media-amazon.com/images/M/MV5BZDA2NmQ4NzYtZDY5My00YzI1LThmMWEtNzRhMWQxYWI5YTBiXkEyXkFqcGdeQXVyNjUwNzk3NDc%40._V1_.jpg"),
        ("Don Corleone receives a visitor", "https://media.newyorker.com/photos/594044d90c240c2a1fd678ce/master/w_2560%2Cc_limit/970324_ra409.jpg"),
        ("Michael faces a turning point", "https://tn.com.ar/resizer/v2/michael-al-pacino-en-la-escena-del-restaurante-donde-asesina-a-un-rival-mafioso-y-a-un-capitan-de-la-policia-foto-archivo-7YYAUTJ2BJGJVHYA3VB5MN4WQU.jpg?auth=713be083828ea205230fe5b97e0c613f8fe1b147d6f19c43496ee995824fa6bf&width=1440"),
        ("Michael at the restaurant", "https://antiheroicblog.wordpress.com/wp-content/uploads/2017/05/michael-shoots.jpg?crop=1&h=518&w=800"),
        ("Don Corleone in his office", "https://bucket-image.inkmaginecms.com/version/mobile/cabinet/2023/08/18bde630-29bd-4aa1-a3ad-b04839050ed1.jpg"),
    ],
}

FILMS = [
    {
        "title": "Inception", "year": 2010, "category": "Sci-Fi", "rating": "PG-13",
        "poster": "https://m.media-amazon.com/images/M/MV5BMjAxMzY3NjcxNF5BMl5BanBnXkFtZTcwNTI5OTM0Mw@@._V1_.jpg",
        "description": "A skilled thief enters dreams to steal secrets, then takes on a dangerous mission to plant an idea in someone's mind.",
        "director": "Christopher Nolan",
        "cast": ["Leonardo DiCaprio", "Joseph Gordon-Levitt", "Elliot Page", "Tom Hardy", "Ken Watanabe", "Marion Cotillard"],
    },
    {
        "title": "Interstellar", "year": 2014, "category": "Sci-Fi", "rating": "PG-13",
        "poster": "https://m.media-amazon.com/images/M/MV5BMTcyMjEzNzcwNV5BMl5BanBnXkFtZTgwODM2Mjk0MzE%40._V1_FMjpg_UY576_.jpg",
        "description": "A team of explorers travels beyond this galaxy to discover whether humanity has a future among the stars.",
        "director": "Christopher Nolan",
        "cast": ["Matthew McConaughey", "Anne Hathaway", "Jessica Chastain", "Michael Caine", "Timothée Chalamet", "Mackenzie Foy"],
    },
    {
        "title": "The Dark Knight", "year": 2008, "category": "Crime", "rating": "PG-13",
        "poster": "https://m.media-amazon.com/images/M/MV5BMTMxNTMwODM0NF5BMl5BanBnXkFtZTcwODAyMTk2Mw@@._V1_.jpg",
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
        "poster": "https://m.media-amazon.com/images/M/MV5BMjIyNTQ5NjQ1OV5BMl5BanBnXkFtZTcwODg1MDU4OA@@._V1_.jpg",
        "description": "A freed man joins a bounty hunter on a journey to rescue his wife from a Mississippi plantation owner.",
        "director": "Quentin Tarantino",
        "cast": ["Jamie Foxx", "Christoph Waltz", "Leonardo DiCaprio", "Kerry Washington", "Samuel L. Jackson"],
    },
    {
        "title": "The Matrix", "year": 1999, "category": "Sci-Fi", "rating": "18+",
        "poster": "https://m.media-amazon.com/images/M/MV5BN2NmN2VhMTQtMDNiOS00NDlhLTliMjgtODE2ZTY0ODQyNDRhXkEyXkFqcGc@._V1_.jpg",
        "description": "A computer hacker discovers that reality is a simulated world and joins a rebellion against the machines.",
        "director": "Lana and Lilly Wachowski",
        "cast": ["Keanu Reeves", "Laurence Fishburne", "Carrie-Anne Moss", "Hugo Weaving", "Joe Pantoliano"],
    },
    {
        "title": "The Godfather", "year": 1972, "category": "Crime", "rating": "18+",
        "poster": "https://m.media-amazon.com/images/M/MV5BM2MyNjYxNmUtYTAwNi00MTYxLWJmNWYtYzZlODY3ZTk3OTFlXkEyXkFqcGdeQXVyNzkwMjQ5NzM@._V1_.jpg",
        "description": "The aging head of a crime family passes control of his empire to his reluctant youngest son.",
        "director": "Francis Ford Coppola",
        "cast": ["Marlon Brando", "Al Pacino", "James Caan", "Diane Keaton", "Robert Duvall"],
    },
]


class Command(BaseCommand):
    help = "Add eight MovieSpace films, their cast, directors, and IMDb poster URLs."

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
                avatar_url = ACTOR_IMAGES.get(name)
                if avatar_url and actor.avatar_url != avatar_url:
                    actor.avatar_url = avatar_url
                    actor.save(update_fields=["avatar_url"])
                slug = re.sub(
                    r"[^a-z0-9]+", "-",
                    unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii").lower(),
                ).strip("-")
                local_avatar = settings.MEDIA_ROOT / "actors" / f"actor-{slug}.jpg"
                if local_avatar.exists():
                    actor.avatar = f"actors/actor-{slug}.jpg"
                    actor.save(update_fields=["avatar"])
                cast_members.append(actor)
            movie.cast.set(cast_members)
            slug = re.sub(r"[^a-z0-9]+", "-", item["title"].lower()).strip("-")
            local_poster = settings.MEDIA_ROOT / "movies" / f"poster-{slug}.jpg"
            if local_poster.exists():
                movie.featured_image = f"movies/poster-{slug}.jpg"
                movie.save(update_fields=["featured_image"])
            for caption, filename in MOVIE_GALLERY.get(item["title"], []):
                local_gallery_image = settings.MEDIA_ROOT / "movies" / "gallery" / filename
                if local_gallery_image.exists():
                    MovieImage.objects.update_or_create(
                        movie=movie,
                        caption=caption,
                        defaults={"image": f"movies/gallery/{filename}"},
                    )
            for caption, image_url in REMOTE_MOVIE_GALLERY.get(item["title"], []):
                MovieImage.objects.update_or_create(
                    movie=movie,
                    caption=caption,
                    defaults={"image": "", "external_url": image_url},
                )
            movie.credits.filter(role="Director").delete()
            MovieCredit.objects.create(
                movie=movie, person_name=item["director"], role="Director"
            )
            self.stdout.write(self.style.SUCCESS(f"Added {movie.title}"))

