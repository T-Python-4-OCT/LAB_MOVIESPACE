from django.db import transaction

from .models import Bookmark, Movie

SESSION_KEY = "favorite_movies"


def get_ids(request) -> list[int]:
    if request.user.is_authenticated:
        return list(request.user.bookmarks.values_list("movie_id", flat=True))
    return [int(movie_id) for movie_id in request.session.get(SESSION_KEY, [])]


def save_ids(request, ids) -> None:
    if not request.user.is_authenticated:
        request.session[SESSION_KEY] = list(ids)


def toggle(request, movie_id: int) -> bool:
    if request.user.is_authenticated:
        with transaction.atomic():
            deleted, _ = Bookmark.objects.filter(user=request.user, movie_id=movie_id).delete()
            if deleted:
                return False
            Bookmark.objects.create(user=request.user, movie_id=movie_id)
            return True

    ids = get_ids(request)
    if movie_id in ids:
        ids.remove(movie_id)
        added = False
    else:
        ids.insert(0, movie_id)
        added = True
    save_ids(request, ids)
    return added


def move_session_to_account(session, user) -> None:
    ids = [int(movie_id) for movie_id in session.get(SESSION_KEY, [])]
    if not ids:
        return
    existing = set(Movie.objects.filter(id__in=ids).values_list("id", flat=True))
    with transaction.atomic():
        Bookmark.objects.bulk_create(
            [Bookmark(user=user, movie_id=movie_id) for movie_id in reversed(ids) if movie_id in existing],
            ignore_conflicts=True,
        )
    session.pop(SESSION_KEY, None)
