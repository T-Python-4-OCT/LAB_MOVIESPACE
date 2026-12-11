from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.contrib import messages

from .models import Review


@login_required(login_url="accounts:signin")
@require_POST
def review_delete(request, review_id):
    if not request.user.has_perm("reviews.delete_review"):
        raise PermissionDenied

    review = get_object_or_404(Review, pk=review_id)
    movie_id = review.movie_id
    review.delete()
    messages.success(request, "Review deleted successfully.", extra_tags="deleted")
    return redirect("movie_detail", movie_id=movie_id)
