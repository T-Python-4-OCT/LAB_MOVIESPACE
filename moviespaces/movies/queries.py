"""Shared ORM annotations for movie, actor and review rating statistics.

Avg and Max operate in the database. Unreviewed movies/actors return None,
which is deliberately not presented as a zero-star review.
"""
from django.db.models import Avg, Count, Max, OuterRef, Subquery

from actors.models import Actor
from movies.models import Movie, Review


def movies_with_scores():
    return Movie.objects.annotate(
        avg_score=Avg("reviews__score"),
        highest_score=Max("reviews__score"),
        review_count=Count("reviews", distinct=True),
    ).order_by("-release_year", "title")


def actors_with_scores():
    # Distinct prevents a movie with several reviews from inflating movie_count.
    # Actor average is across individual reviews of films featuring that actor.
    return Actor.objects.annotate(
        movie_count=Count("movies", distinct=True),
        avg_score=Avg("movies__reviews__score"),
        highest_score=Max("movies__reviews__score"),
        review_count=Count("movies__reviews", distinct=True),
    ).order_by("name")


def reviews_with_movie_scores():
    # A correlated aggregate adds the film's rating stats to every review
    # without grouping review rows or multiplying their count.
    totals = (Review.objects.filter(movie_id=OuterRef("movie_id"))
              .order_by().values("movie_id").annotate(
                  average=Avg("score"), highest=Max("score"), total=Count("id")
              ))
    return Review.objects.select_related("movie").annotate(
        movie_avg_score=Subquery(totals.values("average")[:1]),
        movie_highest_score=Subquery(totals.values("highest")[:1]),
        movie_review_count=Subquery(totals.values("total")[:1]),
    ).order_by("-created_at", "-pk")
