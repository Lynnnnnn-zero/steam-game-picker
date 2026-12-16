"""Command-line interface for exploring the Steam games catalog."""

import argparse
from pathlib import Path

from algorithms import filter_games, recommend_top_k
from currency import format_dual_price, to_eur
from data_access import GameRepository


def format_game(game):
    """Return one compact, readable line for a game."""
    price = format_dual_price(game.price_eur)
    reviews = "unknown" if game.review_count is None else f"{game.review_count:,} reviews"
    return f"{game.title} | {price} | {reviews} | {game.url}"


def print_games(games):
    """Print games, or a message when a query has no matches."""
    games = list(games)
    if not games:
        print("No games matched your request.")
        return
    for game in games:
        print(format_game(game))


def build_parser():
    """Build the command-line parser and its exploration commands."""
    parser = argparse.ArgumentParser(
        description="Browse, search, filter, and recommend games in the catalog."
    )
    parser.add_argument("--db", type=Path, default=Path("data/steam_games.db"))
    commands = parser.add_subparsers(dest="command", required=True)

    import_parser = commands.add_parser("import-csv", help="replace the database from a CSV")
    import_parser.add_argument("csv_path", type=Path)

    commands.add_parser("stats", help="show catalog size and data coverage")

    list_parser = commands.add_parser("list", help="show a sample of games")
    list_parser.add_argument("--limit", type=int, default=10)

    search_parser = commands.add_parser("search", help="search titles and descriptions")
    search_parser.add_argument("query")
    search_parser.add_argument("--limit", type=int, default=10)

    filter_parser = commands.add_parser("filter", help="filter by genre, tag, and budget")
    filter_parser.add_argument("--genre")
    filter_parser.add_argument("--tag")
    filter_parser.add_argument("--max-price", type=float)
    filter_parser.add_argument("--currency", choices=("USD", "CNY"), default="USD")
    filter_parser.add_argument("--limit", type=int, default=10)

    recommend_parser = commands.add_parser(
        "recommend", help="rank matching games by review count"
    )
    recommend_parser.add_argument("--genre")
    recommend_parser.add_argument("--tag")
    recommend_parser.add_argument("--max-price", type=float)
    recommend_parser.add_argument("--currency", choices=("USD", "CNY"), default="USD")
    recommend_parser.add_argument("--limit", type=int, default=5)
    return parser


def main(argv=None):
    """Run one catalog exploration command."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "import-csv":
        from data_access import import_csv

        count = import_csv(args.csv_path, args.db)
        print(f"Imported {count} games into {args.db}.")
        return
    if args.command == "stats":
        repository = GameRepository(args.db)
        print(f"Games: {repository.count()}")
        print(f"Games with prices: {repository.count_with_prices()}")
        print(f"Games with review counts: {repository.count_with_reviews()}")
        return

    if args.limit < 1:
        parser.error("--limit must be at least 1")
    repository = GameRepository(args.db)
    if args.command == "list":
        print_games(repository.list_games(args.limit))
    elif args.command == "search":
        print_games(repository.search(args.query, args.limit))
    else:
        budget = getattr(args, "max_price", None)
        max_price_eur = to_eur(budget, args.currency) if budget is not None else None
        matches = filter_games(
            repository.list_games(),
            genre=getattr(args, "genre", None),
            tag=getattr(args, "tag", None),
            max_price_eur=max_price_eur,
        )
        if args.command == "recommend":
            matches = recommend_top_k(matches, args.limit)
        else:
            matches = matches[: args.limit]
        print_games(matches)


if __name__ == "__main__":
    main()
