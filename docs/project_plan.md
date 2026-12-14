# Project plan (summary)

1. Two sources: A (`ott_cleaned.csv`, IMDb ratings, movies) and D (`Combined_Dataset.csv`, catalog content, movies and TV). Kept separate.
2. Analysis done in `src/`: ratings (`rating_analysis.py`, `more_findings.py`) and catalog (`clean_catalog.py`, `catalog_analysis.py`). Results in `outputs/` and `docs/findings.md`.
3. Dashboard: 7 comparative pages in Power BI (`powerbi/` `.pbix` + `dashboard_preview.html`), building on Alka's single-platform Prime & Netflix drafts; guide in `powerbi/README.md`.
4. SQL: `sql/OTT_Analysis_Queries.sql` (MySQL by Kumari Alka Singh) and `sql/queries.sql` (`24` SQLite verification queries on `ott.db`). Live public website hosting moved to future work; `powerbi/dashboard_preview.html` provides the interactive browser view.
5. Dates: dataset reconciliation, reproducible pipeline, individual End-Sem reports, and unified Group 03 presentation (`slides/`).
6. Scope: ratings analysis (IMDb, Source A) and catalog content analysis (`Combined_Dataset`, Source D); unverified pricing and survey items excluded.
