def watchlist(request):
    """Makes the visitor's watchlist ids available in every template (navbar counter, buttons)."""
    ids = request.session.get("watchlist", []) if hasattr(request, "session") else []
    liked = request.session.get("liked", []) if hasattr(request, "session") else []
    return {"watchlist_ids": ids, "watchlist_count": len(ids), "liked_ids": liked}
