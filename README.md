# Comparative Analysis of Different OTT Platforms (Netflix and Amazon Prime Video)

Capstone-I project, Group 03, IIT Patna.

We compare Netflix and Amazon Prime Video using public Kaggle data (early-2021 snapshots) and present the results through reproducible Python exploratory analysis, MySQL/SQLite queries, and a 7-page comparative Power BI dashboard (`.pbix`/`.pbip` + interactive HTML preview).
Two data sources are used and kept separate:

- **A, ratings:** `data/raw/ott_cleaned.csv` (cleaned by Ajeet on 29 Oct). 15,364 unique movies with IMDb ratings (movies only).
- **D, catalog:** `data/raw/Combined_Dataset.csv` (sourced and combined by Alka from the Prime and Netflix title files). 18,455 titles after cleaning, movies and TV shows, with type, country, age rating, genre and runtime.

## Team

| Member | Work |
|---|---|
| Kumari Alka Singh | Combined catalog sourcing (`Combined_Dataset.csv`), MySQL queries (`OTT_Analysis_Queries.sql`), initial Prime & Netflix Power BI drafts |
| Md. Adnan | IMDb & catalog comparison (`pandas` EDA), catalog cleaning pipeline, 24 SQLite queries, comparative Power BI dashboard, repository |
| Fahim Alam | Cleaning pipeline review, initial comparative slides draft, presentation coordination |
| Rathod Ajeet Vinod | `ott_cleaned.csv` preparation, initial dataset exploration (`netflix_tr2.csv`, `amazon_prime_titles.csv`), End-Sem exploratory report |
| Praanshi Agrawal | Feature engineering review (genre and age-rating mappings), project findings review |

See `docs/contributions.md` for who prepared and reviewed each file.

## How to run

```
pip install -r requirements.txt
python src/prepare_data.py        # A: one record per movie -> data/processed/titles.csv, genres.csv
python src/rating_analysis.py     # A: IMDb comparison -> outputs/results.json, outputs/figures/
python src/more_findings.py       # A: genre-wise, cut-off and other checks -> outputs/more_findings.json
python src/clean_catalog.py       # D: clean catalog -> data/processed/catalog_*.csv
python src/catalog_analysis.py    # D: catalog analysis -> outputs/catalog/
python src/write_docs.py          # findings, cleaning note and Power BI guide -> docs/, powerbi/
python src/build_database.py      # optional: ott.db for SQL
python src/dataset_overlap_check.py   # optional: needs data/raw/extra/ (see data/raw/README.md)
```

## Folders

| Folder | What is in it |
|---|---|
| `data/raw/` | Original CSV files (never edit) |
| `data/mappings/` | Genre mapping (13 groups) and age-rating mapping (4 groups). Our proposal, editable. |
| `data/processed/` | Clean tables used by the analysis, the dashboard and SQL |
| `src/` | Python scripts |
| `outputs/` | Results (JSON, CSV) and figures for ratings; `outputs/catalog/` for the catalog |
| `docs/` | Findings, cleaning note, data notes, plan, roles, contributions |
| `powerbi/` | Comparative Power BI assets (`README.md`, `queries.m`, `measures.dax`, `theme.json`, `dashboard_preview.html`, `screenshots/`, and `.pbix`) |
| `sql/` | Alka's MySQL script (`OTT_Analysis_Queries.sql`) and SQLite verification queries (`queries.sql`, `ott.db`) |
| `slides/` | Unified 15-slide Group 03 capstone presentation (`.pptx`, `.pdf`) and speaker Q&A guide |
| `reports/` | Each member's reports (one folder per member) |

## Main results so far (re-run the scripts to confirm)

- **Ratings (A):** Netflix movies are rated slightly higher than Prime Video movies (median IMDb 6.3 vs 6.0; 27.3% vs 20.7% rated 7.0 or higher). The effect is small and appears in every release period.
- **Catalog (D):** Movies are 70% of Netflix titles and 81% of Prime Video titles. Netflix titles are somewhat newer, its movies are longer (median 98 vs 91 minutes) and it has more adult-rated titles.
- Full list with limits: `docs/findings.md`.

## Important notes

- The files are early-2021 snapshots and are not specific to India. Results describe the data, not the platforms today.
- File A has one row per movie-genre pair; always use `titles.csv` for counts.
- Prime Video country is blank for most titles, so origin is analysed for Netflix only.
- Ratings exist only for movies in file A. Catalog descriptions and metadata are preserved in `data/processed/catalog_titles.csv`.
- Data details: `docs/data_notes.md` and `docs/cleaning_note.md`.
