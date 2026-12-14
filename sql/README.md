# SQL (owner: Kumari Alka Singh)

Queries for the OTT capstone project.

## Files in this folder

1. **`OTT_Analysis_Queries.sql`** (Kumari Alka Singh — MySQL):
   - Creates database `OTT_Analysis` and queries `combined_dataset_` (`Combined_Dataset.csv`, 18,475 raw rows) for total counts, Movie vs TV splits, and platform comparisons.
2. **`queries.sql`** (Extended SQLite set — 24 queries):
   - Runs against `ott.db` built from `data/processed/` (`titles`, `genres`, `catalog_titles`, `catalog_genre_groups`).

## How to run `queries.sql` (SQLite)

1. Install DB Browser for SQLite: https://sqlitebrowser.org/ (free)
2. From the repo root, run: `python src/build_database.py` — creates `ott.db`
3. Open `ott.db` in DB Browser for SQLite
4. Open `sql/queries.sql`, paste queries into the Execute SQL tab and run

## Tables in `ott.db`

| Table | Source | Rows | Content |
|---|---|---|---|
| `titles` | `data/processed/titles.csv` | 15,364 | One row per movie with IMDb rating |
| `genres` | `data/processed/genres.csv` | 24,602 | One row per movie-genre pair |
| `catalog_titles` | `data/processed/catalog_titles.csv` | 18,455 | One row per cleaned title (movies + TV, including `description`, `director`, `cast`, `country`) |
| `catalog_genre_groups` | `data/processed/catalog_genre_groups.csv` | 35,071 | One row per title-genre group |

Note: SQLite has no `MEDIAN` function. True medians are computed in Python (`outputs/imdb_summary.csv` and `outputs/catalog/catalog_summary.csv`).
