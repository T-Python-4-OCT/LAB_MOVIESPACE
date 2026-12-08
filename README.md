# MovieSpace

MovieSpace is a Django movie catalogue. Visitors can browse films and cast profiles, filter the collection and read audience reviews. Signed-in users can rate films and publish reviews.

## Run locally on Windows

From the directory containing `manage.py`, run these commands in PowerShell. The project has been tested with Python 3.14.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_moviespace
.\.venv\Scripts\python.exe manage.py runserver
```

Open [MovieSpace locally](http://127.0.0.1:8000/). For subsequent sessions, run just the final command.

On a fresh database, `seed_moviespace` loads **10 movies, 28 actors, 20 gallery images and 44 sample reviews linked to 10 fictional reviewers** using the bundled assets. Running it again can restore deleted sample entries. Local records live in `db.sqlite3` and uploads in `media/`.

## Accounts and permissions

Run the migrations before using registration or signing in. Choose **Create Account** to register a regular user, then sign in. Ratings use a 1–5 scale. Registration requires a first name, last name, email address and username. Sign in with your username and password. Public reviews show the author's first and last name. Older accounts without a name appear as **MovieSpace member**. Seeded reviewer accounts have no usable password. Their sample email addresses are unverified. Historical reviews without a known author display **Legacy review**.

Create an administrator from the activated virtual environment:

```powershell
python manage.py createsuperuser
```

Sign in at `/admin/` to manage users and permissions. Superusers can manage all movies. For other administrators, enable staff status and grant the required Movie permission (add, change or delete). Editing posters and managing galleries on the public site require change permission on Movie. The Django admin also checks the corresponding Movie image permissions. Anyone can browse actor profiles. On the public site, creating, editing (including portraits), and deleting an actor each require the corresponding Actor permission. Superusers have all three. Grant permissions directly to a user or through a group. Staff status alone grants none of these actions.

## Project layout

- `core/` contains the home page, shared image validation and acceptance tests.
- `movies/` handles movies, cast selection, reviews, gallery images and sample data.
- `actors/` handles actor profiles and filmographies.
- `moviespace/` contains Django settings and project URLs.
- `templates/` and `static/` contain the shared layout, styles, scripts and bundled assets.

## Checks

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```

The tests use a separate database and temporary uploads. They cover navigation, search, filters, reviews, image management, editing, deletion and sample data.

See the [image credits](static/images/CREDITS.md) and [font licence](static/fonts/OFL.txt).
