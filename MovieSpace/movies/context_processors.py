from . import favorites


def favorite_movies(request):
    ids = favorites.get_ids(request)
    return {"favorite_ids": set(ids), "favorite_count": len(ids)}
