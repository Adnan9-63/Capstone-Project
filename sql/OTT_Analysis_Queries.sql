-- Alka's MySQL queries on Combined_Dataset.csv (table: combined_dataset_)
-- Author: Kumari Alka Singh

CREATE DATABASE IF NOT EXISTS OTT_Analysis;
USE OTT_Analysis;

-- 1. Total count
SELECT COUNT(*) AS total_titles
FROM combined_dataset_;

-- 2. Total movies and total TV shows
SELECT type, COUNT(*) AS total
FROM combined_dataset_
GROUP BY type;

-- 3. Total on Prime and on Netflix
SELECT Platform, COUNT(*) AS total
FROM combined_dataset_
GROUP BY Platform;

-- 4. Movies and TV shows on each platform
SELECT Platform, type, COUNT(*) AS total
FROM combined_dataset_
GROUP BY Platform, type;
