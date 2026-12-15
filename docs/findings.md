# Findings Summary (`Combined_Dataset.csv`)

All figures below come directly from **Kumari Alka Singh's `Combined_Dataset.csv`** (`18,475` raw rows → `18,455` cleaned titles after removing `20` duplicate rows; early-2021 Kaggle snapshot). Re-run `python src/clean_catalog.py` and `python src/catalog_analysis.py` to regenerate all tables and charts.

1. **Catalog size & content mix:** Amazon Prime Video is larger (`9,658` vs `8,797` cleaned titles) and more movie-heavy (`80.8%` movies vs `69.6%` on Netflix). Netflix carries a larger share of TV shows (`30.4%` vs `19.2%`).
2. **Release recency:** Netflix's catalog is slightly newer overall (median release year `2017` vs `2016`; `70.6%` released `2015+` vs `56.0%` on Prime Video).
3. **Genre focus (`13` mapped groups):** Drama and Comedy top both platforms. Among movies, Netflix leads in Reality, Talk & Stand-up (`+6` pts) and Documentary (`+5` pts), while Prime Video leads in Thriller, Crime & Mystery (`+8` pts), Action & Adventure (`+6` pts), and Horror (`+5` pts). Among TV shows, Netflix leads in Thriller/Crime (`+15` pts) and Romance (`+9` pts), while Prime Video leads in Animation & Anime (`+10` pts).
4. **Age rating distribution (`4` mapped tiers):** After harmonizing platform-specific certifications into `Kids and all ages`, `Teen and parental guidance`, `Adult`, and `Not rated`, Netflix carries a noticeably higher share of `Adult`-rated content (`46.7%` of movies, `42.9%` of TV shows) than Prime Video (`27.1%` of movies, `12.0%` of TV shows). Prime Video holds more `Kids`-rated content (`17.5%` movies / `30.8%` TV vs `7.2%` / `17.4%` on Netflix).
5. **Movie runtime & TV seasons:** Netflix movies run slightly longer (median `98` minutes vs `91` minutes on Prime Video). Most TV shows on both platforms have only 1 season (`67.0%` Netflix vs `72.4%` Prime Video).
6. **Country origin (Netflix only):** Country metadata is populated for `90.6%` of Netflix titles vs only `7.0%` of Prime Video titles (`93.0%` blank). Among Netflix movies, `41.6%` list United States first (`16.3%` India, `42.1%` Other among known countries).
7. **Data quality fixes verified:** Stripped embedded line breaks inside descriptions and cast fields (eliminating CSV row splits in Power BI and SQL), fixed `3` Netflix rows where runtime slipped into `rating`, flagged `8` Excel-damaged date titles and `2` blank titles, and removed `20` duplicate titles.

## Scope & Limits
- Early-2021 global Kaggle catalog snapshot (`Combined_Dataset.csv`); does not reflect live 2026 catalogs or country-by-country subscription pricing.
- Does not include IMDb viewer ratings or vote counts (`rating` records maturity certifications only).
