# Findings Summary

All figures below describe the supplied early-2021 Kaggle datasets (`Source A` for IMDb ratings, `Source D` for catalog content). Re-run `python src/rating_analysis.py` and `python src/catalog_analysis.py` to regenerate these outputs.

## Part A. Movie IMDb Ratings (Source A — `ott_cleaned.csv`)

1. **Netflix movies hold higher IMDb ratings overall:** Median IMDb `6.3` vs `6.0`; mean `6.23` vs `5.82` (`+0.41`). About `27.3%` of rated Netflix movies score `7.0` or higher compared to `20.7%` on Prime Video (`+6.6` percentage points). *(Limit: movies only, no IMDb vote counts.)*
2. **Consistent across release periods:** Netflix maintains a higher median IMDb rating across all four periods (`6.85` vs `6.0` Before 1980, `6.6` vs `6.0` in `1980–1999` and `2000–2009`, `6.3` vs `5.9` in `2010–2021`), showing recency alone does not explain the gap.
3. **Genre-wise variation:** Netflix has higher medians in Action & Adventure (`6.2` vs `5.6`), Animation (`6.5` vs `6.2`), Comedy (`6.2` vs `5.9`), Crime (`6.3` vs `5.7`), and Drama (`6.4` vs `6.1`). Prime Video leads clearly in Documentary (`7.1` vs `6.9` across `1,937` titles) and slightly in Biography (`6.95` vs `6.8`); Family is close (`6.4` vs `6.3`).
4. **Why Prime Video's mean is lower:** Nearly twice the share of rated Prime Video movies fall below `5.0` IMDb (`24.3%` vs `12.0%` on Netflix), whereas top-rated `8.0+` shares are close (`4.3%` vs `3.5%`).
5. **Same pattern across score cut-offs:** Netflix also leads at `6.0+` (`63.7%` vs `50.3%`), `6.5+` (`45.7%` vs `35.0%`), and `7.5+` (`12.2%` vs `9.3%`). Among `200` rated shared movies (`204` total overlap), `98.5%` share the same IMDb score on both platforms.

## Part B. Catalog Composition (Source D — `Combined_Dataset.csv`)

1. **Catalog size & content mix:** Amazon Prime Video is larger (`9,658` vs `8,797` cleaned titles) and more movie-heavy (`80.8%` movies vs `69.6%` on Netflix; TV shows make up `30.4%` on Netflix vs `19.2%` on Prime Video).
2. **Release recency:** Netflix's catalog is slightly newer overall (median release year `2017` vs `2016`; `70.6%` released `2015+` vs `56.0%` on Prime Video).
3. **Genres (`13` mapped groups):** Drama and Comedy top both catalogs. Among movies, Netflix leads in Reality, Talk & Stand-up (`+6` pts) and Documentary (`+5` pts), while Prime Video leads in Thriller, Crime & Mystery (`+8` pts), Action & Adventure (`+6` pts), and Horror (`+5` pts). Among TV shows, Netflix leads in Thriller/Crime (`+15` pts) and Romance (`+9` pts), while Prime Video leads in Animation & Anime (`+10` pts).
4. **Age ratings (`4` mapped bands):** Netflix carries more `Adult`-rated content (`46.7%` of movies, `42.9%` of TV shows) than Prime Video (`27.1%` of movies, `12.0%` of TV shows).
5. **Movie runtime & TV seasons:** Netflix movies run slightly longer (median `98` minutes vs `91` minutes). Most TV shows on both platforms have a single season (`67.0%` Netflix vs `72.4%` Prime Video).
6. **Country origin (Netflix only):** Country metadata is populated for `90.6%` of Netflix titles vs only `7.0%` of Prime Video titles (`93.0%` blank). Among Netflix titles with known country, movies list US `41.6%`, India `16.3%`, and Other `42.1%`. Linked Indian (`427` titles, median `6.4`) and US (`774` titles, median `6.3`) Netflix movies rate similarly.
