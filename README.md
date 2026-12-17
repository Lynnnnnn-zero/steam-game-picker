# Steam Game Picker

SI 507 capstone project. This command-line tool helps people explore a Steam games catalog by title, genre, tag, and budget. Prices display in both U.S. dollars and Chinese yuan. It can recommend the most-reviewed games that match the selected criteria.

## Requirements

Python 3.10 or newer. The app uses only Python's standard library. Install `pytest` if you want to run the tests.

```bash
python3 -m pip install pytest
```

## Get the data and prepare the database

The app downloads the CSV snapshot from [Zenodo](https://zenodo.org/records/15121027), then imports valid games into a local SQLite database. The Zenodo page describes 3,537 collected games. The downloaded CSV currently contains 2,927 records; the importer skips 23 scrape-error records and stores 2,904 games with valid URLs.

```bash
python3 download_data.py
python3 steam_picker.py import-csv data/steam-games.csv
```

The download command saves the CSV in `data/steam-games.csv`. The import command creates `data/steam_games.db`. Both files are generated locally and do not need to be uploaded to the repository.

## Explore the catalog

Show basic data coverage:

```bash
python3 steam_picker.py stats
```

Browse the first ten records:

```bash
python3 steam_picker.py list --limit 10
```

Search game titles and descriptions:

```bash
python3 steam_picker.py search horror --limit 10
```

Filter by a Spanish genre or tag and a maximum budget in USD or CNY:

```bash
python3 steam_picker.py filter --genre Rol --tag Cooperativos --max-price 30 --currency USD
```

Get the five most-reviewed matching games:

```bash
python3 steam_picker.py recommend --tag Cooperativos --max-price 30 --currency USD --limit 5
```

Genre and tag matching ignores capitalization and searches within the source labels. A price cap excludes games with missing prices. The source stores prices in euros; the interface converts them to USD and CNY with ECB reference rates from December 11, 2026 (EUR 1 = USD 1.0820 = CNY 7.2284). Choose either USD or CNY for the maximum budget. Conversions are estimates and Steam may use a different regional price. Review counts are parsed from the source's localized text. Recommendations rank by review count, a popularity signal that does not measure game quality or personal fit.

## Run tests

```bash
python3 -m pytest
```

The tests cover parsing, class invariants, filtering, URL deduplication, SQLite access, and the top-k ranking behavior.

## Clean-clone check

After pushing the repository, check that the instructions work in a fresh folder:

```bash
git clone https://github.com/Lynnnnnn-zero/steam-game-picker.git steam-game-picker-check
cd steam-game-picker-check
python3 -m pip install pytest
python3 download_data.py
python3 steam_picker.py import-csv data/steam-games.csv
python3 -m pytest
python3 steam_picker.py stats
python3 steam_picker.py recommend --tag Cooperativos --max-price 30 --currency USD --limit 5
```

## Files

`game.py` defines the `Game` domain class. `data_access.py` parses the CSV and reads and writes SQLite. `algorithms.py` contains filters and the top-k priority-queue selection. `currency.py` converts source prices and budgets. `steam_picker.py` provides the command-line interface. `download_data.py` fetches the source CSV. `tests/` contains the pytest suite. `SPEC.md` records the design contract and algorithm analysis. `AI_LOG.md` records project-related AI assistance.

## Data attribution

Carlos Díez García and Pedro Vega Navarro. (2025). *Steam Games - UOC Project* [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.15121027. Licensed under CC BY-SA 4.0. Currency conversion uses [ECB reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html).
