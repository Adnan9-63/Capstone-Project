# Power BI Dashboard

Owner: **Md. Adnan** (building on **Kumari Alka Singh's** initial single-platform Prime and Netflix drafts).

- **`OTT_Comparative_Dashboard.pbix`** — Ready-to-open 7-page interactive Power BI workbook with embedded data from `data/processed/`.
- **`screenshots/`** — Exported PNG snapshots of all 7 pages (`page1_overview.png` through `page7_origin_notes.png`).

## Dashboard Pages

| Page | Focus |
|---|---|
| **1. Overview** | Platform & content type slicers, total titles, movie share, median release year, 2015+ share |
| **2. Mix & Years** | Movies vs TV share, release-period breakdown, year trend |
| **3. Genres** | 13 standardized genre groups across Netflix and Prime Video |
| **4. Age Ratings** | 4 harmonized age bands (`Kids and all ages`, `Teen and parental guidance`, `Adult`, `Not rated`) |
| **5. Runtime & Seasons** | Median movie runtime (`98` vs `91` min) and TV show season counts |
| **6. Ratings (IMDb)** | Source A IMDb movie scores (`2,725` vs `12,301`), medians (`6.3` vs `6.0`), `7.0+` & `<5.0` shares, eras & genres |
| **7. Origin & Notes** | Netflix country breakdown (`90.6%` filled; replaces blocked Bing Map) & data notes |

## Key Verification Numbers

| Metric | Netflix | Prime Video |
|---|---|---|
| Total Titles (`Combined_Dataset.csv`) | `8,797` | `9,658` |
| Movie Share / Median Release Year | `69.6%` / `2017` | `80.8%` / `2016` |
| Median Movie Runtime | `98 min` | `91 min` |
| Rated Movies (`ott_cleaned.csv`) | `2,725` | `12,301` |
| Median IMDb / Rated `7.0+` Share | `6.3` / `27.3%` | `6.0` / `20.7%` |
