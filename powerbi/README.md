# Power BI Dashboard

Owner: **Md. Adnan** (building on **Kumari Alka Singh's** single-platform Prime and Netflix dashboards).

- **`OTT_Comparative_Dashboard.pbix`** — Ready-to-open 6-page interactive Power BI workbook built on Alka's `Combined_Dataset.csv` (`catalog_titles.csv` & `catalog_genre_groups.csv`).
- **`screenshots/`** — Exported PNG snapshots of all 6 pages (`page1_overview.png` through `page6_origin_notes.png`).

## Dashboard Pages

| Page | Focus |
|---|---|
| **1. Overview** | Platform & content type slicers, total titles (`8,797` vs `9,658`), movie share, median release year, 2015+ share |
| **2. Mix & Years** | Movies vs TV share, release-period breakdown, release year trend |
| **3. Genres** | `13` standardized genre groups across Netflix and Prime Video |
| **4. Age Ratings** | `4` mapped age tiers (`Kids and all ages`, `Teen and parental guidance`, `Adult`, `Not rated`) |
| **5. Runtime & Seasons** | Median movie runtime (`98` vs `91` min) and TV show season counts |
| **6. Origin & Data Notes** | Netflix country origin (`90.6%` known; replaces org-blocked Bing Map) & cleaning notes |

## Key Verification Numbers

| Metric | Netflix | Prime Video |
|---|---|---|
| Total Titles (Cleaned) | `8,797` | `9,658` |
| Movies / TV Shows | `6,124 (69.6%)` / `2,673 (30.4%)` | `7,804 (80.8%)` / `1,854 (19.2%)` |
| Median Release Year | `2017` (`70.6%` 2015+) | `2016` (`56.0%` 2015+) |
| Adult Share (Movies / TV) | `46.7%` / `42.9%` | `27.1%` / `12.0%` |
| Median Movie Runtime | `98 min` | `91 min` |
