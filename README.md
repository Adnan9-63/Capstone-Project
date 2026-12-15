# Comparative Analysis of Different OTT Platforms (Netflix and Amazon Prime Video)

Capstone-I project, Group 03, Indian Institute of Technology Patna.

This repository compares **Netflix** and **Amazon Prime Video** using **Alka's `Combined_Dataset.csv`** (`18,475` raw rows → `18,455` cleaned titles, early-2021 Kaggle snapshot) across Python (`pandas` + `matplotlib`), MySQL & SQLite queries, a 6-page Power BI dashboard (`OTT_Comparative_Dashboard.pbix`), and the **Bingeverse** web recommender (`website/`).

## Team Roles (Group 03)

| Member | Role |
|---|---|
| **Kumari Alka Singh** | Combined dataset (`Combined_Dataset.csv`); SQL queries (`OTT_Analysis_Queries.sql`); Netflix & Prime Power BI dashboards; Bingeverse website (`website/`) |
| **Md. Adnan** | Analysis of age ratings; 6-page comparative Power BI dashboard (`OTT_Comparative_Dashboard.pbix`); SQLite checks; repository management |
| **Fahim Alam** | Data cleaning and preparation review; project presentation |
| **Rathod Ajeet Vinod** | Initial data collection and exploratory analysis for Netflix and Amazon Prime Video |
| **Praanshi Agrawal** | Feature engineering (`data/mappings/` genres & age groups); project findings; presentation work |

## How to Run

```bash
pip install -r requirements.txt
python src/clean_catalog.py      # Cleans Combined_Dataset.csv -> data/processed/
python src/catalog_analysis.py   # Computes summary CSVs & charts -> outputs/catalog/
python src/build_database.py     # Builds local SQLite database (ott.db) for sql/queries.sql
```

Open **`website/index.html`** directly in any browser (click **"Continue with Demo Account"**) to use the Bingeverse Recommender built on the `18,475`-title combined catalog.

## Repository Structure

| Folder | Contents |
|---|---|
| `data/raw/` | Original unedited `Combined_Dataset.csv` |
| `data/mappings/` | Lookup tables mapping genres into `13` groups and age certifications into `4` tiers |
| `data/processed/` | Cleaned CSV tables (`catalog_titles.csv`, `catalog_genre_groups.csv`) used by Python, SQL, and Power BI |
| `src/` | Three Python scripts for cleaning, analysis, and SQLite setup (`clean_catalog.py`, `catalog_analysis.py`, `build_database.py`) |
| `outputs/catalog/` | Summary CSV tables and PNG charts (`outputs/catalog/figures/`) |
| `sql/` | Alka's MySQL script (`OTT_Analysis_Queries.sql`) and `11` SQLite verification queries (`queries.sql`) |
| `powerbi/` | Alka's single-platform `.pbix` dashboards (`Amazon_Prime_Dashboard_Alka.pbix`, `Netflix_Dashboard_Alka.pbix`), Adnan's 6-page `OTT_Comparative_Dashboard.pbix`, and `screenshots/` |
| `website/` | Alka's Bingeverse web recommender (`index.html`, `style.css`, `script.js`, `data.js`) |
| `docs/` | Plain-language findings summary (`findings.md`) |

## Key Findings Summary (`Combined_Dataset.csv`)

- **Catalog Size & Mix:** Prime Video holds more titles (`9,658` vs `8,797`) and a higher movie share (`80.8%` vs `69.6%`); Netflix offers more TV shows (`30.4%` vs `19.2%`).
- **Release Recency:** Netflix titles are slightly newer (median `2017` vs `2016`; `70.6%` released `2015+` vs `56.0%`).
- **Genres & Age Ratings:** Drama and Comedy lead both platforms. Netflix carries significantly more Adult-rated titles (`46.7%` movies / `42.9%` TV vs `27.1%` / `12.0%` on Prime Video).
- **Runtime & Origin:** Netflix movies run longer (median `98` vs `91` minutes). Country origin is `90.6%` populated on Netflix vs only `7.0%` on Prime Video (`93.0%` blank).
- Full summary: [docs/findings.md](docs/findings.md).
