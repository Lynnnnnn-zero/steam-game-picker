# Project specification

## 1. What the system does

Steam Game Picker reads a CSV snapshot of Steam store games, stores normalized fields in SQLite, and lets a user explore the catalog from a command-line interface. It accepts a title or description search, optional genre and tag text, and an optional maximum budget in USD or CNY. Prices display in both USD and CNY, with review counts and Steam links. Its recommendation command returns up to *k* matching games ranked by review count.

The user provides the CSV by running `python3 download_data.py`, then imports it with `python3 steam_picker.py import-csv data/steam-games.csv`. The output is a local SQLite database at `data/steam_games.db`. The command-line interface provides `stats`, `list`, `search`, `filter`, and `recommend`.

## 2. Data contract

### Source

The source is the *Steam Games - UOC Project* dataset by Carlos Díez García and Pedro Vega Navarro, published on Zenodo in 2025. The Zenodo page describes 3,537 collected games in a March 2025 snapshot. The downloaded CSV file parses to 2,927 records. Twenty-three records are marked as scrape errors, leaving 2,904 games with valid URLs for the database. The project downloads `steam-games.csv` from the Zenodo record at `https://zenodo.org/records/15121027/files/steam-games.csv?download=1`.

### Fields used

The importer requires `title`, `genres`, `url`, `price`, `tags`, and `reviews`. It also reads `description`. It ignores other source fields.

* `title`, `genres`, `description`, `url`, and `tags` are read as text and trimmed at the edges.
* `price` is parsed from Spanish euro notation such as `9,75€` into a numeric euro amount. Blank prices become unknown. The source euro amount is converted for display and budget filtering.
* `reviews` is parsed by retaining its digits, so `8.679.136 reseñas` becomes `8679136`. Blank or non-numeric review fields become unknown.
* Rows marked with `is_error=1` and rows with a blank URL are skipped. When duplicate URLs occur, only the first row is kept.

The importer assumes the source is a UTF-8 CSV with a header and Spanish-style decimal punctuation. Currency display uses ECB reference rates dated 2026-12-11: EUR 1 = USD 1.0820 and CNY 7.2284. USD and CNY budgets are converted back to euros before filtering. Rates are a dated reference, not a live store quote, and Steam regional prices may differ. The source is a historical snapshot, and prices, tags, reviews, and availability may have changed since collection. The dataset's labels and text may be Spanish. Steam review count is used as a popularity proxy, not an endorsement or quality score.

## 3. Data structure and algorithm decision

Each row is represented by an immutable `Game` object. SQLite stores the imported catalog and enforces unique Steam URLs. For a user query, the repository reads candidate rows, and `filter_games` scans them once for the genre, tag, and price conditions. Filtering costs O(n) time for *n* loaded records and O(m) output space for *m* matches.

The recommendation uses `heapq.nlargest(k, candidates, key=review_count)`. It keeps a bounded heap for the top *k* items, using O(n log k) time and O(k) extra space. The command-line recommendation calls this implementation. Review counts missing from the source rank as zero. Python preserves input order for tied keys, so ties follow source order.

An alternative is to sort all *n* matching candidates in descending review count and take the first *k*. That costs O(n log n) time and O(n) additional space. A heap is a better fit when a user asks for five recommendations from a larger catalog because it selects a small result set without sorting every candidate. A full sort would be simpler if users needed to inspect the complete ranked catalog.

## 4. Falsification line

The recommendation claim is false if `recommend_top_k` does not return the requested number of highest-review matching games in descending review-count order when at least *k* candidates exist. `tests/test_project.py::test_top_five_are_the_five_highest_review_counts` checks this with deliberately unsorted counts and would fail if the function returned the first five rows or ranked the counts in ascending order.
