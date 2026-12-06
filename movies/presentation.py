"""Prepare movie data for the home page's image and trailer carousel."""

from .trailers import TRAILERS

FEATURED_MOVIES = ("Interstellar", "Inception")

EDITOR_PICKS = (
    ("Arrival", "A different perspective", "Some encounters change the way you see everything.", "01"),
    ("Mad Max: Fury Road", "Pure adrenaline", "One road. No brakes. A world that never slows down.", "02"),
    ("The Grand Budapest Hotel", "Escape the ordinary", "Check into a beautifully eccentric adventure.", "03"),
)


def build_editor_picks(movies):
    """Pair editorial copy with existing films and their own gallery photography."""
    by_title = {movie.title: movie for movie in movies}
    picks = []
    for title, mood, tagline, number in EDITOR_PICKS:
        movie = by_title.get(title)
        if not movie or not movie.featured_image:
            continue
        gallery = list(movie.gallery.all())
        scene = gallery[min(1, len(gallery) - 1)] if gallery else None
        picks.append({
            "movie": movie, "mood": mood, "tagline": tagline, "number": number,
            "image": scene.image.url if scene else movie.featured_image.url,
        })
    return picks


def build_spotlight_slides(movies):
    """Keep the opening films stable when gallery images are added or removed."""
    featured_order = {title: index for index, title in enumerate(FEATURED_MOVIES)}
    spotlight_movies = sorted(
        movies, key=lambda movie: featured_order.get(movie.title, len(FEATURED_MOVIES))
    )
    slides = []

    for movie in spotlight_movies:
        if not movie.featured_image:
            continue

        gallery = list(movie.gallery.all())
        trailer_id, start_seconds = TRAILERS.get(movie.title, ("", 0))
        slides.append(
            {
                "movie": movie,
                "image": gallery[0].image.url if gallery else movie.featured_image.url,
                "wide": bool(gallery),
                "trailer": trailer_id,
                "start": start_seconds,
            }
        )

    return slides
