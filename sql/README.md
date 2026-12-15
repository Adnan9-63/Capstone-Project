# SQL Queries (Owner: Kumari Alka Singh)

Queries for the Group 03 OTT capstone project on `Combined_Dataset.csv`.

## Files in This Folder

1. **`OTT_Analysis_Queries.sql`** (MySQL — Kumari Alka Singh):
   - Creates database `OTT_Analysis` and queries `combined_dataset_` (`18,475` rows from `Combined_Dataset.csv`) for total titles, Movie vs TV splits, and platform comparisons.
2. **`queries.sql`** (SQLite — `11` verification queries):
   - Runs against `ott.db` built from `data/processed/` (`catalog_titles`, `catalog_genre_groups`).

## How to Run `queries.sql` (SQLite)

1. Install DB Browser for SQLite: https://sqlitebrowser.org/
2. From the repo root, run: `python src/build_database.py` (creates `ott.db`)
3. Open `ott.db` in DB Browser for SQLite and execute the queries in `sql/queries.sql`

## Tables in `ott.db`

| Table | Source CSV | Rows | Contents |
|---|---|---|---|
| `catalog_titles` | `data/processed/catalog_titles.csv` | `18,455` | One row per cleaned title (movies + TV shows, release year, age group, runtime, seasons, origin, description) |
| `catalog_genre_groups` | `data/processed/catalog_genre_groups.csv` | `35,071` | One row per title-genre group (`13` standardized groups) |

Note: SQLite has no built-in `MEDIAN` function. Exact medians are computed in Python and saved in `outputs/catalog/catalog_summary.csv`.
