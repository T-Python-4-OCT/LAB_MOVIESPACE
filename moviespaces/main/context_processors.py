from movies.models import Movie


def menu(request):
    """The categories in the Movies menu of the navigation bar (on every page)."""
    return {"menu_categories": Movie.Category.choices}
