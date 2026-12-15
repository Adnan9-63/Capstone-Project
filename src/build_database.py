"""
Load the cleaned Combined Dataset tables into a local SQLite database (ott.db).

Run from the repository root (after python src/clean_catalog.py):
    python src/build_database.py
Creates ott.db with tables: catalog_titles, catalog_genre_groups
Then run the queries in sql/queries.sql (for example in DB Browser for SQLite).
"""
import sqlite3
import pandas as pd

con = sqlite3.connect("ott.db")
pd.read_csv("data/processed/catalog_titles.csv").to_sql("catalog_titles", con, if_exists="replace", index=False)
pd.read_csv("data/processed/catalog_genre_groups.csv").to_sql("catalog_genre_groups", con, if_exists="replace", index=False)
for t in ("catalog_titles", "catalog_genre_groups"):
    print(t, con.execute("SELECT COUNT(*) FROM " + t).fetchone()[0], "rows")
con.close()
