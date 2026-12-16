"""Catalog filtering and ranking algorithms."""

import heapq


def filter_games(games, genre=None, tag=None, max_price_eur=None):
    """Return games containing the requested genre/tag and within the price cap.

    A game with an unknown price is excluded when a price cap is supplied.
    Matching is case-insensitive and treats each source string as searchable
    text because the source uses Spanish labels separated by hyphens.
    """
    if max_price_eur is not None and max_price_eur < 0:
        raise ValueError("Maximum price cannot be negative.")
    results = []
    for game in games:
        if genre and genre.casefold() not in game.genres.casefold():
            continue
        if tag and tag.casefold() not in game.tags.casefold():
            continue
        if max_price_eur is not None:
            if game.price_eur is None or game.price_eur > max_price_eur:
                continue
        results.append(game)
    return results


def recommend_top_k(games, limit=5):
    """Return the most-reviewed games using a bounded min-heap.

    Runtime is O(n log k) and extra space is O(k), where n is the number of
    candidates and k is the requested result count. Missing review counts rank
    as zero. Python's heap selection preserves input order for tied keys.
    """
    if limit < 1:
        raise ValueError("Recommendation limit must be at least 1.")
    return heapq.nlargest(
        limit,
        games,
        key=lambda game: game.review_count if game.review_count is not None else 0,
    )
