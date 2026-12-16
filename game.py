"""Domain objects for Steam game discovery."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Game:
    """A game with a non-empty title and Steam URL, and nonnegative known values.

    Prices are stored in euros because the source dataset uses euros. Review
    counts may be unknown when the source record has no parseable count. A
    known price and review count cannot be negative.
    """

    title: str
    genres: str
    description: str
    url: str
    price_eur: float | None
    tags: str
    review_count: int | None

    def __post_init__(self):
        """Enforce the minimum fields needed to identify and display a game."""
        if not self.title.strip():
            raise ValueError("A game title cannot be empty.")
        if not self.url.strip():
            raise ValueError("A game URL cannot be empty.")
        if self.price_eur is not None and self.price_eur < 0:
            raise ValueError("A game price cannot be negative.")
        if self.review_count is not None and self.review_count < 0:
            raise ValueError("A review count cannot be negative.")
