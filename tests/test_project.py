"""Tests for Steam catalog parsing, filtering, ranking, and persistence."""

import csv

import pytest

from algorithms import filter_games, recommend_top_k
from currency import EUR_TO_CNY, EUR_TO_USD, to_cny, to_eur, to_usd
from data_access import GameRepository, import_csv, parse_euro_price, parse_review_count
from game import Game


def make_game(title, reviews, genre="Acción", tags="Aventura", price=5.0):
    """Make a small game record for isolated tests."""
    return Game(title, genre, "A demo game", f"https://example.test/{title}", price, tags, reviews)


def test_localized_values_parse_correctly():
    assert parse_euro_price("9,75€") == pytest.approx(9.75)
    assert parse_euro_price("1.234,50€") == pytest.approx(1234.50)
    assert parse_review_count("8.679.136 reseñas de usuarios") == 8679136
    assert parse_review_count("") is None


def test_currency_conversions_display_both_and_convert_budgets():
    assert to_usd(10) == pytest.approx(10 * EUR_TO_USD)
    assert to_cny(10) == pytest.approx(10 * EUR_TO_CNY)
    assert to_eur(10 * EUR_TO_USD, "USD") == pytest.approx(10)
    assert to_eur(10 * EUR_TO_CNY, "CNY") == pytest.approx(10)


def test_game_invariants_reject_empty_title_and_negative_price():
    with pytest.raises(ValueError):
        Game(" ", "", "", "https://example.test/game", None, "", None)
    with pytest.raises(ValueError):
        make_game("Bad price", 1, price=-0.01)


def test_filter_matches_genre_tag_and_price():
    games = [make_game("A", 1, genre="Acción", tags="Aventura"),
             make_game("B", 2, genre="Puzzle", tags="Aventura", price=8),
             make_game("C", 3, genre="Acción", tags="Terror", price=None)]
    results = filter_games(games, genre="acción", tag="aventura", max_price_eur=6)
    assert [game.title for game in results] == ["A"]


def test_top_five_are_the_five_highest_review_counts():
    games = [make_game(f"Game {n}", reviews) for n, reviews in enumerate([12, 88, 4, 61, 35, 99, 50])]
    # This fails if a plausible broken implementation sorts ascending or returns
    # the first five rows instead of the five highest-review games.
    assert [game.review_count for game in recommend_top_k(games, 5)] == [99, 88, 61, 50, 35]


def test_import_deduplicates_urls_and_searches(tmp_path):
    csv_path = tmp_path / "games.csv"
    rows = [
        {"title": "R.E.P.O.", "genres": "Acción", "description": "Co-op horror", "url": "https://store.test/1", "price": "9,75€", "tags": "Terror", "reviews": "63.401 reseñas"},
        {"title": "Duplicate", "genres": "Acción", "description": "duplicate", "url": "https://store.test/1", "price": "5€", "tags": "Terror", "reviews": "1 reseña"},
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    db_path = tmp_path / "data" / "games.db"
    assert import_csv(csv_path, db_path) == 1
    repository = GameRepository(db_path)
    assert repository.count() == 1
    assert repository.search("horror")[0].title == "R.E.P.O."
    assert repository.list_games()[0].price_eur == pytest.approx(9.75)
