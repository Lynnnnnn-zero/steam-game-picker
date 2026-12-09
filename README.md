# Steam Game Picker

SI 507 capstone project: a small program that helps me choose a game from my Steam library. The planned project will filter by genre or tag and a U.S. dollar price limit, then compare sorting every match with a priority queue for finding the top five.

## Current progress

The first step is working: `steam_picker.py` reads the Zenodo CSV fields and imports games into SQLite. It stores the source price as `price_eur`; currency conversion and game recommendations are later steps.

The included `steam_games_sample.csv` is a three-row demo sample based on the Zenodo preview. It is not the full 3,537-game dataset.

## Run the demo

```bash
python3 steam_picker.py --csv steam_games_sample.csv --db data/steam_games.db
```

Expected output:

```text
Loaded 3 games from steam_games_sample.csv into data/steam_games.db.
```

## Use the full dataset

1. Download `steam-games.csv` from [Zenodo](https://zenodo.org/records/15121027).
2. Save it as `data/steam-games.csv`.
3. Run:

```bash
python3 steam_picker.py --csv data/steam-games.csv --db data/steam_games.db
```

The source dataset lists prices in euros and its genre and tag values come from the Spanish Steam store. The planned price limit will use U.S. dollars, so the project will convert prices before filtering.

## Data attribution

Carlos Díez García and Pedro Vega Navarro. (2025). *Steam Games - UOC Project* [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.15121027. Licensed under CC BY-SA 4.0.
