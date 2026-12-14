# Comparative Analysis of Different OTT Platforms (Netflix and Amazon Prime Video)

Capstone-I project, Group 03, Indian Institute of Technology Patna.

This repository compares **Netflix** and **Amazon Prime Video** using early-2021 Kaggle datasets across simple Python scripts (`pandas` + `matplotlib`), MySQL and SQLite queries, and a 7-page Power BI dashboard. Two source datasets are kept separate so catalog breadth and IMDb ratings stay accurate:

- **Source A (IMDb Movie Ratings):** `data/raw/ott_cleaned.csv` (`24,664` rows → `15,364` unique movies, `15,026` with IMDb ratings).
- **Source D (Combined Catalog):** `data/raw/Combined_Dataset.csv` (`18,475` raw rows → `18,455` cleaned movies & TV shows covering release years, genres, age groups, duration, and countries).

## Team Roles (Group 03)

| Member | Role |
|---|---|
| **Kumari Alka Singh** | SQL database and queries; combined dataset (`Combined_Dataset.csv`, `sql/OTT_Analysis_Queries.sql`) |
| **Md. Adnan** | Analysis of ratings; Power BI dashboards; repository management |
| **Fahim Alam** | Data cleaning and preparation; project presentation |
| **Rathod Ajeet Vinod** | Data collection and analysis for Netflix and Amazon Prime Video (`ott_cleaned.csv`) |
| **Praanshi Agrawal** | Feature engineering (`data/mappings/`); project findings; presentation work |

## How to Run

```bash
pip install -r requirements.txt
python src/prepare_data.py       # Cleans Source A -> data/processed/titles.csv, genres.csv
python src/clean_catalog.py      # Cleans Source D -> data/processed/catalog_titles.csv, catalog_genre_groups.csv
python src/rating_analysis.py    # Computes IMDb summary CSVs -> outputs/
python src/catalog_analysis.py   # Computes catalog summary CSVs & charts -> outputs/catalog/
python src/build_database.py     # Builds local SQLite database (ott.db) for sql/queries.sql
```

## Repository Structure

| Folder | Contents |
|---|---|
| `data/raw/` | Original unedited CSV datasets (`ott_cleaned.csv`, `Combined_Dataset.csv`) |
| `data/mappings/` | Lookup tables mapping genres into `13` groups and age tags into `4` tiers |
| `data/processed/` | Four cleaned CSV tables shared by Python, SQL (`ott.db`), and Power BI |
| `src/` | Five short Python scripts for cleaning, summary tables/charts, and SQLite setup |
| `outputs/` | Summary CSV tables and the 4 core PNG charts (`outputs/figures/`, `outputs/catalog/figures/`) |
| `sql/` | Alka's MySQL script (`OTT_Analysis_Queries.sql`) and 24 SQLite cross-check queries (`queries.sql`) |
| `powerbi/` | 7-page comparative Power BI dashboard (`OTT_Comparative_Dashboard.pbip`), formulas, and `screenshots/` |
| `docs/` | Plain-language summary of results (`findings.md`) |

## Key Findings Summary

- **Ratings (Source A):** Netflix movies score higher overall (median IMDb `6.3` vs `6.0`; `27.3%` vs `20.7%` rated `7.0+`), while Prime Video leads in Documentary (`7.1` vs `6.9`) and carries more titles below `5.0` (`24.3%` vs `12.0%`).
- **Catalog (Source D):** Prime Video has more titles (`9,658` vs `8,797`) and a higher movie share (`80.8%` vs `69.6%`). Netflix has slightly newer titles (median `2017` vs `2016`), longer movies (`98` vs `91` minutes), and more Adult-rated titles (`46.7%` vs `27.1%` among movies).
- Full summary: [docs/findings.md](docs/findings.md).
