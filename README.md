# H&HMDb — Movies, Actors & Reviews

H&HMDb is a movie database website in the style of IMDb, built with **Django (MVT) and function-based views**
for the LAB_MOVIEWSPACE assignment. Visitors browse, search and sort movies, explore their cast and director,
keep a watchlist and browse freely. **Signed-in users** rate and review movies (1–5); **Editors** add, edit
and delete movies and actors, **Moderators** delete reviews (see *Accounts and permissions* below).

> **Academic project note:** accounts and permissions were added in the Authentication lab. A real production
> website would also need a proper secret key, `DEBUG=False`, and a real web server for static and media files.
> H&HMDb is a class project inspired by movie databases and is not affiliated with IMDb.

---

## Features

| Page | URL | What it does |
|---|---|---|
| 1. Home | `/` | Featured slider with "Up next" (best-rated movies), Top rated carousel, Browse by genre, Top cast, Timeless classics, Directors, Latest user reviews |
| 2. All Movies | `/movies/` | Numbered list (or grid) with posters, rating, director and stars; title search (`icontains`), genre + age-rating filters, sort (year, rating, reviews, A–Z), Apply / Reset, Add Movie |
| 3. Movie page | `/movies/<id>/` | IMDb-style title page: rating blocks, poster, main still, photos (lightbox), top cast, user reviews, details, more like this, more from the director, Rate/Review dialog, Edit / Delete |
| 4. Add Movie | `/movies/add/` | ModelForm with poster upload and cast selection (with a quick filter) |
| 5. Edit Movie | `/movies/<id>/edit/` | Edit everything, replace the poster, change the cast, upload **several gallery images at once**, remove single images |
| 6. Delete Movie | `/movies/<id>/delete/` | Confirmation page — deletes only on POST |
| 7. Celebs | `/actors/` | Numbered actor list with photo and "known for", name search, Directors section, Add Actor |
| 8. Actor page | `/actors/<id>/` | Photo, biography, known for, filmography, Edit / Delete |
| 9. Add Actor | `/actors/add/` | ModelForm with photo upload |
| 10. Edit Actor | `/actors/<id>/edit/` | Edit details and replace the photo |
| 11. Delete Actor | `/actors/<id>/delete/` | Confirmation page — deletes only on POST |
| Director page | `/actors/directors/<id>/` | Director with the movies they directed |
| Search | `/search/?q=…&type=all\|titles\|people` | Header search: titles (also by cast or director) and people |
| Suggestions | `/search/suggest/?q=…` | JSON for the live suggestions under the search box |
| Watchlist | `/watchlist/` | Your saved movies (kept in the browser with `localStorage` — no account needed) |

Every page extends `templates/base.html` (header with logo, Menu, search with suggestions, Watchlist; footer).

### What JavaScript adds (`static/js/hhmdb.js`)

- Full-screen **Menu**, live **search suggestions** (keyboard ↑ ↓ Enter, press `/` to jump to search)
- **Watchlist**: the ribbon on every poster and the Watchlist buttons, with a counter in the header
- **Swiper** carousels and the home slider · **GLightbox** photo viewer
- **Rate dialog** with star hover · list/grid view switch (remembered) · back-to-top · toasts

Every page still works without JavaScript (the watchlist needs it).

## Project structure

```text
HHMDb_Project/
├── manage.py
├── config/                  settings.py, urls.py, asgi.py, wsgi.py
├── core/                    home, search, suggestions, watchlist, seed + import commands, 404
│   ├── famous_movies.py     data of the 14 movies (used by the seed command)
│   ├── views.py  urls.py  signals.py  templatetags/hhmdb.py
│   ├── management/commands/seed_hhmdb.py, import_movie_images.py
│   ├── seed_assets/         posters and gallery stills used by the seed command (Pexels)
│   └── templates/core/      home.html, search.html, watchlist.html
├── movies/                  Movie + MovieImage models, list/detail/add/edit/delete, gallery
├── actors/                  Actor + Director models, list/detail/add/edit/delete
├── reviews/                 Review model (linked to its user), ReviewForm, add_review view
├── accounts/                sign up, sign in, sign out, user profiles (Authentication + Profiles labs)
├── templates/               base.html, 404.html, partials/ (cards, list rows, ribbon, rating, icons…)
├── static/                  css/hhmdb.css, js/hhmdb.js, fonts/ (Roboto), images/, vendor/ (Swiper, GLightbox)
├── media/                   uploaded images (posters, stills, photos)
├── db.sqlite3               SQLite database with everything already loaded
├── requirements.txt
├── CREDITS.md
└── README.md
```

The libraries are stored in `static/vendor/`, so the site works offline — nothing is loaded from the internet.

## Models

- **Movie** (`movies`): `title`, `description`, `release_year` (PositiveSmallIntegerField, 1888 → 5 years ahead),
  `category` (Action, Horror, Comedy, Drama, Sci-Fi, Romance), `age_rating` (PG, 13+, 16+, 18+),
  `cast` → ManyToMany to `"actors.Actor"`, `director` → ForeignKey to `"actors.Director"` (optional),
  `featured_image` (ImageField), `created_at`.
- **MovieImage** (`movies`): `movie` → ForeignKey to Movie (CASCADE), `image` (ImageField).
- **Actor** (`actors`): `name`, `bio`, `avatar` (ImageField).
- **Director** (`actors`): `name`, `bio`, `avatar` — so each movie can show its director.
- **Review** (`reviews`): `movie` → ForeignKey (CASCADE), `text`, `score` (1–5 choices), `created_at` (`auto_now_add`).

Average scores are always calculated with ORM aggregation (`Avg`, `Count`) — nothing is stored or invented.
When an image row is deleted or replaced, its file is removed from `media/` (`core/signals.py`).

---

## Run it on Windows with VS Code

1. **Install** [Python 3.11+](https://www.python.org/downloads/) (tick *Add Python to PATH*) and [VS Code](https://code.visualstudio.com/) with the **Python** extension.
2. **Unzip** the project and open the `HHMDb_Project` folder in VS Code (*File → Open Folder…*).
3. Open a terminal in VS Code (*Terminal → New Terminal*) and create a virtual environment:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```
   If PowerShell blocks the script, run this once and try again:
   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```
4. Select the interpreter: `Ctrl+Shift+P` → *Python: Select Interpreter* → choose `.\venv\Scripts\python.exe`.
5. Install the requirements:
   ```powershell
   pip install -r requirements.txt
   ```
6. Make sure the database is up to date (the included `db.sqlite3` already has all movies, people and images):
   ```powershell
   python manage.py migrate
   ```
7. Run the server and open http://127.0.0.1:8000/
   ```powershell
   python manage.py runserver
   ```
8. **Create the Admin account** (needed to add, edit or delete movies and actors) — choose your own username and password:
   ```powershell
   python manage.py createsuperuser
   ```
   The same account opens the Django admin panel at http://127.0.0.1:8000/admin/.

macOS / Linux: same steps, but activate with `source venv/bin/activate` and use `python3`.

### Sample data

`python manage.py seed_hhmdb` loads **14 well-known movies** (Inception, Interstellar, The Dark Knight,
The Matrix, Mad Max: Fury Road, Gladiator, The Shawshank Redemption, Forrest Gump, Titanic, La La Land,
The Shining, A Quiet Place, The Godfather, The Grand Budapest Hotel) with their directors (12) and five main cast
members each (67 actors), 8 gallery images per movie and 28 sample reviews. It is safe to run again —
nothing is duplicated. On its own it only uses the free Pexels images in `core/seed_assets/` (unofficial covers,
people without photos). `python manage.py seed_hhmdb --reset` deletes all movies, actors, directors and reviews
first and loads everything fresh — **this also removes the official posters, stills and photos** in the included
database (you can bring them back with `import_movie_images`).

### Your own posters, stills and people photos

```powershell
python manage.py import_movie_images Movie_Galleries
```

One folder per movie named `Title (year)` (e.g. `Mad Max - Fury Road (2015)`), each part optional:

- an image whose name starts with `poster` → replaces the movie's poster;
- a `Gallery` folder → replaces the movie's whole gallery (`seed_hhmdb` will not overwrite it);
- a `People` folder with `Director_01_<name>.jpg` / `Actor_01_<name>.jpg` → photos of that movie's director
  and cast (cropped to a square).

You can also put `Actors/<Name>.jpg` and `Directors/<Name>.jpg` next to the movie folders.

**The included database already has these imported:** the official posters of all 14 movies, photos of all
67 actors and 12 directors, and film stills for 10 movies (see CREDITS.md). Posters and stills are © their studios
and are here for a private class demo only — don't push `db.sqlite3` and `media/` with them to a public repo.

## Accounts and permissions (Authentication + Authorization labs)

| Account type | How | Browse / rate / review | Movies (add · edit · delete) | Actors (add · edit · delete) | Delete reviews | Django admin |
|---|---|---|---|---|---|---|
| Visitor | not signed in | browse only (invited to sign up) | ✘ → sign-in page | ✘ → sign-in page | ✘ | ✘ |
| **Viewer** | group `Viewer` (every new sign-up) | ✔ | ✘ → 403 | ✘ → 403 | ✘ → 403 | ✘ |
| **Moderator** | group `Moderators` | ✔ | ✘ → 403 | ✘ → 403 | ✔ (cannot edit reviews) | ✘ |
| **Editor** | group `Editors` | ✔ | ✔ ✔ ✔ | ✔ ✔ ✔ | ✘ → 403 | ✘ |
| **Admin** | your superuser | ✔ | ✔ ✔ ✔ | ✔ ✔ ✔ | ✔ | ✔ |

* Built only with Django's own **permissions** (`movies.*_movie`, `actors.*_actor`, `reviews.delete_review`) and
  **groups** (created by `accounts/migrations/0003_editor_viewer_groups.py` and `0004_editors_moderators_groups.py`).
* Views check `request.user.has_perm("movies.add_movie")` etc. (`movies/views.py`, `actors/views.py`); templates show
  buttons with `{% if perms.movies.delete_movie %}`. Hidden buttons are also protected in the backend (403 page).
* The header shows the username and the account type badge (Admin / Editor / Moderator / Viewer).
* Manage users, groups and single permissions in Django admin (`/admin/` → Users / Groups).
* Demo accounts: `python manage.py create_demo_users --password "Demo-pass-2026"` → `editor_demo`, `moderator_demo`, `viewer_demo`.
* Full Arabic report and demo steps: **`PERMISSIONS_LAB_AR.md`**.
* Sign up: `/accounts/signup/` · Sign in / out: `/accounts/login/` and the header button (log out is POST only).
* Reviews belong to users (`Review.user`); old reviews without a user show as “Visitor”.

## User profiles (Profiles lab)

Every user has a public profile at `/accounts/users/<username>/` (click your name in the header, or any review author):

* **Who they are:** photo (or initials), full name, @username, *Admin* badge, member since, location, bio, favourite genre.
* **Their ratings:** number of reviews, average rating given, movies rated, most reviewed genre, a 5→1 rating
  breakdown, “Top rated by …” (their 4–5 star movies) and every review with the movie poster — newest first, 6 per page.
* **Only the owner** sees their email and role, and the *Edit profile* and *Change password* buttons.
* **Edit profile** (`/accounts/profile/edit/`): first / last name, email (must be unique), location, favourite genre,
  bio (max 500 characters) and a photo (max 3 MB, can be removed). It edits the signed-in user only.
* **Change password** (`/accounts/password/`): you stay signed in afterwards.
* `Profile` (accounts/models.py) is created automatically for every new user by a `post_save` signal; a data
  migration created one for every user that already existed. In the Django admin the profile appears inside each user.

### Tests

```powershell
python manage.py test
```

90 automated tests (15 for the Authentication lab in `accounts/tests.py`, 11 for the Profiles lab in
`accounts/test_profiles.py`, 17 for the Authorization lab in `accounts/test_permissions.py`) cover the checklist:
Admin / Editor / Moderator / Viewer permissions including direct URL access, user profiles (stats, breakdown, privacy, editing, photo,
password change), sign up,
sign in / out, reviews saved with their author, admin-only create / edit / delete (visitor → sign-in page,
regular user → 403), the sign-up invitation for visitors, home page sections, search, category and age-rating filters
(alone and together), sorting, reset, actor search, create / edit / delete for movies and actors (delete needs a
confirmation page and a POST), review scores limited to 1–5, reviews on the right movie and on the home
page, movie ↔ actor navigation, multiple gallery uploads, removing single images, navigation and footer
on every page, CSRF, site search and its JSON suggestions, the watchlist page, the seed command and the image
import command. The layout was checked in a browser at desktop (1440 px) and mobile (390 px) widths.

## Tech

Python · Django 5.2 · function-based views · Django ORM · ModelForms · Messages framework · JsonResponse · SQLite ·
Pillow · HTML5 · CSS3 · JavaScript · [Swiper](https://swiperjs.com/) 11 · [GLightbox](https://biati-digital.github.io/glightbox/) 3 ·
Roboto font. No React, no REST framework, no external APIs.

Images and libraries: see [CREDITS.md](CREDITS.md).
