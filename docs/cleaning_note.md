# Cleaning Note

## Source A: `ott_cleaned.csv` (Ratings, Movies Only)
Script: `src/prepare_data.py` -> outputs `data/processed/titles.csv` and `data/processed/genres.csv`.
- Raw file contains `24,664` rows (one row per movie-genre pair).
- Grouped into unique `(platform, Title, Year)` records: `15,364` records (`12,605` Prime Video, `2,759` Netflix); `204` movies appear on both platforms (`15,026` have a valid IMDb score).
- `IMDb = 0.0` (`2` rows) and `"Unknown"` age labels were converted to missing (`NaN`).
- When a multi-genre movie had repeated rows, the first IMDb score was retained.

## Source D: `Combined_Dataset.csv` (Catalog, Movies & TV Shows)
Script: `src/clean_catalog.py` -> outputs `data/processed/catalog_titles.csv`, `data/processed/catalog_genre_groups.csv`, and `data/processed/catalog_imdb_link.csv`.
- Raw file contains `18,475` rows (`8,807` Netflix + `9,668` Prime Video).

| Cleaning Step | Result |
|---|---|
| Unique key | Created `catalog_key` (`N-` or `P-` prefix + `show_id`) since `show_id` repeats across platforms |
| Missing titles | `2` blank titles kept and flagged (`title_missing`) |
| Date-formatted titles | `8` titles stored as Excel dates flagged (`title_damaged`) without guessing text |
| Misplaced runtime cells | Fixed `3` Netflix rows where runtime (`min`) was placed in the `rating` column |
| Duplicate rows | Removed `20` exact `(platform, type, normalized_title, release_year)` duplicates (`18,455` final rows) |
| Embedded newlines | Stripped `\r` and `\n` inside text fields (`title`, `director`, `cast`, `country`, `listed_in`, `description`) so CSV rows load cleanly in Power BI and SQL |
| Final split | `8,797` Netflix (`6,124` movies + `2,673` TV shows); `9,658` Prime Video (`7,804` movies + `1,854` TV shows) |
| Runtime & seasons | Extracted numeric `runtime_min` (movies) and `seasons` (TV shows) from `duration` |
| Country origin | Extracted `country_first` -> `India` / `United States` / `Other` / `Unknown` (`90.6%` filled on Netflix vs `7.0%` on Prime Video) |
| Age rating tiers | Mapped platform certifications to `4` groups (`Kids and all ages`, `Teen and parental guidance`, `Adult`, `Not rated`) using `data/mappings/age_rating_mapping.csv` (`0` unmapped) |
| Genre groups | Protected `"Arts, Entertainment, and Culture"` commas, split tags, and mapped to `13` comparable groups (+ `"Other / not a genre"`) using `data/mappings/genre_mapping.csv` (`0` unmapped) |
| Shared titles & IMDb link | `195` matching titles across platforms (`on_both`); `catalog_imdb_link.csv` links `2,135` Netflix and `1,191` Prime Video movies to Source A IMDb scores |
