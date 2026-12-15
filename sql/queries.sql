-- OTT Capstone SQLite Queries (Combined_Dataset.csv)
-- Group 03, IIT Patna — Capstone-I
-- Database: ott.db (created by: python src/build_database.py)
--
-- Tables:
--   catalog_titles(catalog_key, show_id, platform, type, title, release_year, ...)
--   catalog_genre_groups(catalog_key, platform, type, genre_group)
--
-- Dataset: data/raw/Combined_Dataset.csv (18,475 raw -> 18,455 cleaned titles)
-- Note: SQLite has no MEDIAN function. True medians are in outputs/catalog/catalog_summary.csv.
-- How to run: open ott.db in DB Browser for SQLite, paste any query and press Run.

-- Q1. Total titles per platform and type
SELECT platform, type, COUNT(*) AS titles
FROM catalog_titles
GROUP BY platform, type
ORDER BY platform, type;

-- Q2. Share of movies vs TV shows per platform
SELECT platform,
       ROUND(100.0 * SUM(CASE WHEN type = 'Movie' THEN 1 ELSE 0 END) / COUNT(*), 1) AS movie_pct,
       ROUND(100.0 * SUM(CASE WHEN type = 'TV Show' THEN 1 ELSE 0 END) / COUNT(*), 1) AS tvshow_pct
FROM catalog_titles
GROUP BY platform;

-- Q3. Average release year per platform and type
-- (True median release year is 2017 Netflix / 2016 Prime from Python)
SELECT platform, type, ROUND(AVG(release_year), 0) AS avg_year
FROM catalog_titles
GROUP BY platform, type;

-- Q4. Share of titles released 2015 or later
SELECT platform,
       ROUND(100.0 * SUM(CASE WHEN release_year >= 2015 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_2015_plus
FROM catalog_titles
GROUP BY platform;

-- Q5. Release period breakdown per platform
SELECT platform, release_period, COUNT(*) AS titles
FROM catalog_titles
GROUP BY platform, release_period
ORDER BY period_order, platform;

-- Q6. Age rating distribution per platform and type
SELECT platform, type, age_group, COUNT(*) AS titles
FROM catalog_titles
GROUP BY platform, type, age_group
ORDER BY platform, type, age_order;

-- Q7. Genre distribution per platform and type (excluding catch-all label)
SELECT platform, type, genre_group, COUNT(DISTINCT catalog_key) AS titles
FROM catalog_genre_groups
WHERE genre_group != 'Other / not a genre'
GROUP BY platform, type, genre_group
ORDER BY platform, type, titles DESC;

-- Q8. Titles present on both platforms
SELECT title, release_year, type
FROM catalog_titles
WHERE on_both = 1
  AND title_missing = 0
GROUP BY title_key, type
ORDER BY title;

-- Q9. Average movie runtime per platform
-- (True median movie runtime is 98 min Netflix / 91 min Prime from Python)
SELECT platform,
       COUNT(runtime_min) AS movies_with_runtime,
       ROUND(AVG(runtime_min), 1) AS avg_runtime_min
FROM catalog_titles
WHERE type = 'Movie' AND runtime_min IS NOT NULL
GROUP BY platform;

-- Q10. Netflix titles by first-listed country of origin
SELECT type, origin_group, COUNT(*) AS titles
FROM catalog_titles
WHERE platform = 'Netflix'
GROUP BY type, origin_group
ORDER BY type, titles DESC;

-- Q11. How much of Prime Video's country column is filled
SELECT
    SUM(CASE WHEN country_known = 1 THEN 1 ELSE 0 END) AS known,
    SUM(CASE WHEN country_known = 0 THEN 1 ELSE 0 END) AS unknown,
    ROUND(100.0 * SUM(CASE WHEN country_known = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_known
FROM catalog_titles
WHERE platform = 'Prime Video';
