# MovieSpaces

LAB_MOVIESPACES: a movie website inspired by IMDb, built with Django (MVT, function-based views) and SQLite.
Visitors discover movies, explore their casts, write reviews, and add, edit and delete movies and actors. No accounts or login.

## Run it

```
python -m venv venv
venv\Scripts\activate            # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies     # adds the 10 sample movies, 29 actors, gallery images and reviews
python manage.py runserver
```

Open http://127.0.0.1:8000/

`python manage.py seed_movies --reset` deletes all the movies and actors, then adds the samples again.

## Pages

| Page | Path |
|---|---|
| Home (top rated + recently released movies, top actors, latest reviews) | `/` |
| All Movies (title search, category and age rating filters, Reset) | `movies/` |
| Movie Details (gallery, cast links, reviews + review form) | `movies/<movie_id>/` |
| Add Movie | `movies/add/` |
| Edit Movie (+ add and remove gallery images) | `movies/<movie_id>/edit/` |
| Delete Movie | `movies/<movie_id>/delete/` |
| All Actors (name search) | `actors/` |
| Actor Details | `actors/<actor_id>/` |
| Add Actor | `actors/add/` |
| Edit Actor | `actors/<actor_id>/edit/` |
| Delete Actor | `actors/<actor_id>/delete/` |

## Apps

- `main`: home page, `base.html` (navigation + footer), the CSS.
- `movies`: `Movie`, `MovieImage` (gallery) and `Review` models.
- `actors`: `Actor` model.

## Models

- `Movie`: title, description, release_year, category (choices), age_rating (choices), cast (ManyToMany to Actor, `related_name="movies"`), featured_image
- `MovieImage`: movie (ForeignKey, CASCADE, `related_name="gallery"`), image
- `Review`: movie (ForeignKey, CASCADE, `related_name="reviews"`), text, score (choices 1-5), created_at
- `Actor`: name, bio, avatar

## Notes

- Search and filters use GET (`?q=night&category=horror&age_rating=16%2B`) with `icontains`, so part of a title or name works with any capital letters.
- Forms that save or delete use POST with `{% csrf_token %}`. Image forms use `enctype="multipart/form-data"` and `request.FILES`.
- A gallery holds up to 10 images. Images over 5 MB are refused.
- No JavaScript: the menus open with CSS (`:hover` / `:focus-within`).
- The sample posters, gallery images and actor photos are in `movies/seed_images/` and `actors/seed_images/`
  (a student project, not for publishing). To change them, put new images with the same names in those folders
  and run `python manage.py seed_movies --reset`, or replace one from Edit Movie / Edit Actor.
