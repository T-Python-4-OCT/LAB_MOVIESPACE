SESSION_KEY = "favorite_movies"


def get_ids(request) -> list[int]:
    return [int(movie_id) for movie_id in request.session.get(SESSION_KEY, [])]


def save_ids(request, ids) -> None:
    request.session[SESSION_KEY] = list(ids)


def toggle(request, movie_id: int) -> bool:
    ids = get_ids(request)
    if movie_id in ids:
        ids.remove(movie_id)
        added = False
    else:
        ids.insert(0, movie_id)
        added = True
    save_ids(request, ids)
    return added
