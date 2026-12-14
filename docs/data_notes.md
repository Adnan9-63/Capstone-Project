# Data Notes

## Active Datasets Kept Separate

| Track | Raw File | Rows (Raw -> Clean) | Scope & Coverage | Main Limitations |
|---|---|---|---|---|
| **Source A (Ratings)** | `data/raw/ott_cleaned.csv` | `24,664` rows -> `15,364` unique movies (`2,759` Netflix, `12,605` Prime Video) | Movies with IMDb scores (`15,026` rated) and raw genres (early-2021 snapshot) | One row per movie-genre pair; no TV shows; no runtime or country columns; no IMDb vote counts |
| **Source D (Catalog)** | `data/raw/Combined_Dataset.csv` | `18,475` -> `18,455` titles (`8,797` Netflix, `9,658` Prime Video) | Movies & TV shows (`1920–2021`) with type, genres, age rating, duration, country, director, cast, and description | No IMDb scores; `93.0%` of Prime Video rows leave `country` blank; platform-specific genre and age-rating tags |

## Why Source A and Source D Are Not Merged Into One Master Table
- Initial exploratory work tested `netflix_tr2.csv` (extends to `2024`) alongside `amazon_prime_titles.csv` (stops at `2021`), before adopting `Combined_Dataset.csv` (Source D) so both platforms align at early `2021`.
- Matching movies by normalized `(title, year)` links `78%` of Netflix's Source A movies (`2,135`) but only `15%` of Prime Video's Source D catalog movies (`1,191`). Merging both files would drop most Prime Video titles, so Source A is kept for IMDb ratings and Source D for catalog composition, with `catalog_imdb_link.csv` used only for Netflix origin comparisons.

## Scope & Limits
- Both CSVs are early-2021 global Kaggle snapshots, not live India-specific platform libraries today.
- Subscription pricing and viewer watch-history counts are not included in these datasets.
- Genre (`13` groups) and age-rating (`4` bands) mappings live in `data/mappings/`.
