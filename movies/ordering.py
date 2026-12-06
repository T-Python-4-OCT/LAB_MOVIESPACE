"""Named ordering choices shared by the movie list and recommendations."""

from django.db.models import F
from django.db.models.functions import Lower

SORT_OPTIONS = [
    ("newest", "Newest releases"),
    ("imdb", "Highest IMDb rating"),
    ("community", "Highest MovieSpace rating"),
    ("title", "Title A–Z"),
]

# Only these keys can select database fields; never pass a GET value to order_by.
SORT_FIELDS = {
    "newest": ("-release_year", Lower("title"), "pk"),
    "imdb": (
        F("imdb_rating").desc(nulls_last=True),
        "-release_year",
        Lower("title"),
        "pk",
    ),
    "community": (
        F("average_score").desc(nulls_last=True),
        "-release_year",
        Lower("title"),
        "pk",
    ),
    "title": (Lower("title"), "-release_year", "pk"),
}
