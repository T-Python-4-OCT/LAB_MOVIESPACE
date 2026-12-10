from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def is_favorite(context, movie):
    request = context['request']
    if not request.user.is_authenticated:
        return False
    if not hasattr(request, '_favorite_movie_ids'):
        request._favorite_movie_ids = set(
            request.user.favorite_movies.values_list('pk', flat=True)
        )
    return movie.pk in request._favorite_movie_ids
