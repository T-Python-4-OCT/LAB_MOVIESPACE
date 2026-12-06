from django.utils.translation import gettext_lazy as _


def ui_strings(request):
    return {
        "ui_strings": {
            "trailer": _("Trailer"),
            "backgroundTrailer": _("Trailer playing in the background"),
            "soundOn": _("Turn trailer sound on"),
            "soundOff": _("Mute trailer"),
            "updating": _("Updating…"),
            "searchHint": _("Start typing a movie title or an actor's name."),
            "movies": _("Movies"),
            "actors": _("Actors"),
            "actorMovieOne": _("1 movie on MovieSpace"),
            "actorMovieMany": _("{n} movies on MovieSpace"),
            "nothingFound": _("Nothing found for “{q}”. Try another word."),
        }
    }
