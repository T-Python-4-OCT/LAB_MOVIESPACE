# 🎬 MovieSpace

### Discover Movies. Explore Stars. Share Your Ratings. 🍿

**MovieSpace** is an IMDb-inspired movie website built with **Django**. Visitors can browse movies, explore actors and their filmographies, view movie galleries, and share reviews — all **without creating an account**.

The project follows Django's **Model–View–Template (MVT)** architecture and uses **function-based views**.

## ✨ Key Features

- 🎞️ **Home Page:** Browse movies ordered by release year, top actors ranked by their movie appearances, and the latest reviews.
- 🔎 **Movie Search & Filters:** Search by movie title, filter by category and age rating, combine filters, and reset the results. The home page also supports searching by actor name.
- 🌟 **Actor Profiles:** View each actor's avatar, biography, and linked movies; search for actors by name.
- 🎥 **Movie Details:** See the poster, description, release year, category, age rating, and cast, with links to actor profiles.
- 🖼️ **Image Galleries:** Upload multiple images for a movie, display them in its gallery, and remove individual images while editing.
- ⭐ **Ratings & Reviews:** Rate movies from **1 to 5 stars**, with an optional written review. Recent reviews appear on the home page.
- ✏️ **Movie & Actor Management:** Add, update, and delete entries, including posters and avatars. Deletion requires a confirmation page.
- ✅ **Form Validation:** Django ModelForms validate movie, actor, and review submissions and display helpful error messages.

## 🗂️ Main Pages

| Page | What You Can Do |
|---|---|
| **Home** | Explore movies, popular actors, and recent reviews. |
| **All Movies** | Search, filter, and add movies. |
| **Movie Details** | View movie information, cast, gallery, and reviews. |
| **All Actors** | Search and browse actor profiles. |
| **Actor Details** | Read a biography and explore the actor's movies. |
| **Add / Edit / Delete** | Manage movies and actors through forms and confirmation pages. |

## 🛠️ Technologies

- **Backend:** Python, Django
- **Frontend:** HTML, CSS, Bootstrap
- **Database:** SQLite
- **Images:** Pillow and Django `ImageField`
- **Architecture:** Django MVT, function-based views, and ModelForms

## 🧩 Data Models

MovieSpace uses four main models:

- **Movie:** Title, description, release year, category, age rating, cast, and featured image.
- **Actor:** Name, biography, and avatar.
- **Review:** Movie, star rating, optional comment, and creation date.
- **MovieImage:** Images belonging to a movie's gallery.

Movies and actors are connected through a **many-to-many relationship**, so visitors can navigate from a movie's cast to an actor's filmography and back.

## 🚀 Run Locally

**1. Clone the repository:**

```bash
git clone https://github.com/mohammedd392/LAB_MOVIESPACE.git
```

**2. Open the project folder that contains `manage.py` and `requirements.txt`.**

**3. Install the dependencies and prepare the database:**

```bash
python -m pip install -r requirements.txt
python manage.py migrate
```

**4. Start the development server:**

```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000/** in your browser.

> **Note:** This is an educational project without user authentication. Movie and actor management features are available to visitors. Run it locally for development and demonstration.

---

**Made with Django — enjoy exploring MovieSpace!** 🎬✨