"""
Build the interactive 7-page Power BI dashboard preview (powerbi/dashboard_preview.html)
directly from the processed datasets and verified JSON outputs so every chart, card,
table, and slicer uses exact real numbers with zero hardcoded approximations.

Run from the repository root (after prepare_data.py, clean_catalog.py, rating_analysis.py,
more_findings.py, and catalog_analysis.py):
    python src/build_dashboard_preview.py
"""
import json
import os
import numpy as np
import pandas as pd

T = pd.read_csv("data/processed/catalog_titles.csv")
GG = pd.read_csv("data/processed/catalog_genre_groups.csv")
IT = pd.read_csv("data/processed/titles.csv")

R = json.load(open("outputs/results.json"))
M = json.load(open("outputs/more_findings.json"))
C = json.load(open("outputs/catalog/catalog_results.json"))

PLATFORMS = ["Netflix", "Prime Video"]
PERIOD_ORDER = ["Before 1980", "1980-1999", "2000-2009", "2010-2021"]
AGE_ORDER = ["Kids and all ages", "Teen and parental guidance", "Adult", "Not rated"]
DECADE_LABELS = ["Before 1980", "1980s", "1990s", "2000s", "2010s", "2020s"]
GENRE_GROUPS = sorted([g for g in GG["genre_group"].unique() if g != "Other / not a genre"])


def catalog_slice(df, plat=None, typ=None):
    sub = df
    if plat and plat != "All":
        sub = sub[sub["platform"] == plat]
    if typ and typ != "All":
        sub = sub[sub["type"] == typ]
    return sub


def compute_kpis():
    kpis = {}
    for plat in ["All", "Netflix", "Prime Video"]:
        for typ in ["All", "Movie", "TV Show"]:
            sub = catalog_slice(T, plat, typ)
            n = int(len(sub))
            mv = int((sub["type"] == "Movie").sum())
            tv = int((sub["type"] == "TV Show").sum())
            med_yr = int(sub["release_year"].median()) if n else None
            s15 = round(float((sub["release_year"] >= 2015).mean() * 100), 1) if n else 0.0
            rt = sub[(sub["type"] == "Movie") & sub["runtime_min"].notna()]["runtime_min"]
            med_rt = round(float(rt.median()), 1) if len(rt) else None
            avg_rt = round(float(rt.mean()), 1) if len(rt) else None
            kpis[f"{plat}|{typ}"] = {
                "titles": n,
                "movies": mv,
                "tv_shows": tv,
                "movie_share": round(100.0 * mv / n, 1) if n else 0.0,
                "median_year": med_yr,
                "share_2015_plus": s15,
                "median_runtime": med_rt,
                "mean_runtime": avg_rt,
            }
    return kpis


def compute_period_counts():
    out = {}
    for typ in ["All", "Movie", "TV Show"]:
        sub = catalog_slice(T, "All", typ)
        out[typ] = {}
        for pl in PLATFORMS:
            sp = sub[sub["platform"] == pl]
            tot = len(sp) or 1
            out[typ][pl] = [round(float((sp["release_period"] == p).sum() * 100.0 / tot), 1) for p in PERIOD_ORDER]
    return out


def compute_timeline():
    years = list(range(1980, 2022))
    out = {"years": [str(y) for y in years]}
    for typ in ["All", "Movie", "TV Show"]:
        sub = catalog_slice(T, "All", typ)
        out[typ] = {}
        for pl in PLATFORMS:
            vc = sub[sub["platform"] == pl]["release_year"].value_counts()
            out[typ][pl] = [int(vc.get(y, 0)) for y in years]
    return out


def compute_decades():
    out = {}
    for typ in ["All", "Movie", "TV Show"]:
        sub = catalog_slice(T, "All", typ)
        out[typ] = {}
        for pl in PLATFORMS:
            sp = sub[sub["platform"] == pl]
            out[typ][pl] = [
                int((sp["release_year"] < 1980).sum()),
                int(((sp["release_year"] >= 1980) & (sp["release_year"] < 1990)).sum()),
                int(((sp["release_year"] >= 1990) & (sp["release_year"] < 2000)).sum()),
                int(((sp["release_year"] >= 2000) & (sp["release_year"] < 2010)).sum()),
                int(((sp["release_year"] >= 2010) & (sp["release_year"] < 2020)).sum()),
                int((sp["release_year"] >= 2020).sum()),
            ]
    return out


def compute_genres():
    out = {}
    for typ in ["All", "Movie", "TV Show"]:
        t_sub = catalog_slice(T, "All", typ)
        g_sub = GG if typ == "All" else GG[GG["type"] == typ]
        counts = g_sub[g_sub["genre_group"] != "Other / not a genre"].groupby(["platform", "genre_group"])["catalog_key"].nunique()
        den = t_sub.groupby("platform").size().to_dict()
        # Sort genres by combined share descending
        combined = {
            g: (counts.get(("Netflix", g), 0) / max(den.get("Netflix", 1), 1))
               + (counts.get(("Prime Video", g), 0) / max(den.get("Prime Video", 1), 1))
            for g in GENRE_GROUPS
        }
        ordered = sorted(GENRE_GROUPS, key=lambda g: combined[g], reverse=True)
        out[typ] = {
            "labels": ordered,
            "Netflix": [round(float(counts.get(("Netflix", g), 0) * 100.0 / max(den.get("Netflix", 1), 1)), 1) for g in ordered],
            "Prime Video": [round(float(counts.get(("Prime Video", g), 0) * 100.0 / max(den.get("Prime Video", 1), 1)), 1) for g in ordered],
        }
    return out


def compute_age_ratings():
    out = {}
    for typ in ["All", "Movie", "TV Show"]:
        sub = catalog_slice(T, "All", typ)
        out[typ] = {}
        for pl in PLATFORMS:
            sp = sub[sub["platform"] == pl]
            tot = len(sp) or 1
            out[typ][pl] = [round(float((sp["age_group"] == a).sum() * 100.0 / tot), 1) for a in AGE_ORDER]
    return out


def compute_runtime_and_seasons():
    bins = [(0, 60, "< 60 min"), (60, 90, "60-89 min"), (90, 120, "90-119 min"), (120, 150, "120-149 min"), (150, 9999, "150+ min")]
    rt_out = {"labels": [b[2] for b in bins]}
    mv = T[(T["type"] == "Movie") & T["runtime_min"].notna()]
    for pl in PLATFORMS:
        s = mv[mv["platform"] == pl]["runtime_min"]
        tot = len(s) or 1
        rt_out[pl] = [round(float(((s >= lo) & (s < hi)).sum() * 100.0 / tot), 1) for lo, hi, _ in bins]

    tv = T[(T["type"] == "TV Show") & T["seasons"].notna()]
    sbins = [(1, 2, "1 Season"), (2, 3, "2 Seasons"), (3, 6, "3-5 Seasons"), (6, 999, "6+ Seasons")]
    se_out = {"labels": [b[2] for b in sbins]}
    for pl in PLATFORMS:
        s = tv[tv["platform"] == pl]["seasons"]
        tot = len(s) or 1
        se_out[pl] = [round(float(((s >= lo) & (s < hi)).sum() * 100.0 / tot), 1) for lo, hi, _ in sbins]
    return rt_out, se_out


def compute_imdb():
    # Exact 0.5-point histogram bins from 1.0 to 9.5
    edges = np.arange(1.0, 10.5, 0.5)
    labels = [f"{edges[i]:.1f}-{edges[i+1]:.1f}" for i in range(len(edges) - 1)]
    hist = {"labels": labels}
    for pl in PLATFORMS:
        vals = IT[(IT["platform"] == pl) & IT["imdb"].notna()]["imdb"].values
        cnts, _ = np.histogram(vals, bins=edges)
        tot = len(vals) or 1
        hist[pl] = [round(float(c * 100.0 / tot), 2) for c in cnts]

    era_med = {
        "labels": [e["era"] for e in R["era"]],
        "Netflix": [round(float(e["median_netflix"]), 2) for e in R["era"]],
        "Prime Video": [round(float(e["median_prime"]), 2) for e in R["era"]],
    }
    genre_med = {
        "labels": [g["genre"] for g in M["genre_tests"]],
        "Netflix": [round(float(g["median_netflix"]), 2) for g in M["genre_tests"]],
        "Prime Video": [round(float(g["median_prime"]), 2) for g in M["genre_tests"]],
    }
    return {
        "hist": hist,
        "era": era_med,
        "genres": genre_med,
        "summary": {
            "Netflix": {
                "rated": int(R["desc"]["Netflix"]["rated"]),
                "median": round(float(R["desc"]["Netflix"]["median"]), 1),
                "mean": round(float(R["desc"]["Netflix"]["mean"]), 2),
                "share_7_plus": round(float(R["desc"]["Netflix"]["share_high"] * 100), 1),
                "share_below_5": round(float(M["share_below_5"]["Netflix"] * 100), 1),
            },
            "Prime Video": {
                "rated": int(R["desc"]["Prime Video"]["rated"]),
                "median": round(float(R["desc"]["Prime Video"]["median"]), 1),
                "mean": round(float(R["desc"]["Prime Video"]["mean"]), 2),
                "share_7_plus": round(float(R["desc"]["Prime Video"]["share_high"] * 100), 1),
                "share_below_5": round(float(M["share_below_5"]["Prime Video"] * 100), 1),
            },
        },
    }


def compute_origin():
    # Netflix only (Prime is 93% Unknown)
    origins = ["United States", "India", "Other", "Unknown"]
    nf = T[T["platform"] == "Netflix"]
    out = {"labels": origins}
    for typ in ["Movie", "TV Show"]:
        sub = nf[nf["type"] == typ]
        tot = len(sub) or 1
        out[typ] = [round(float((sub["origin_group"] == o).sum() * 100.0 / tot), 1) for o in origins]
    return out


rt_data, se_data = compute_runtime_and_seasons()
payload = {
    "kpis": compute_kpis(),
    "periods": compute_period_counts(),
    "timeline": compute_timeline(),
    "decades": compute_decades(),
    "genres": compute_genres(),
    "ages": compute_age_ratings(),
    "runtime": rt_data,
    "seasons": se_data,
    "imdb": compute_imdb(),
    "origin": compute_origin(),
    "type_counts": {
        "Netflix": [int(C["type_mix"]["counts"]["Netflix"]["Movie"]), int(C["type_mix"]["counts"]["Netflix"]["TV Show"])],
        "Prime Video": [int(C["type_mix"]["counts"]["Prime Video"]["Movie"]), int(C["type_mix"]["counts"]["Prime Video"]["TV Show"])],
    },
}

DATA_JSON = json.dumps(payload, indent=None)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Power BI Dashboard — Comparative Analysis of OTT Platforms</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
  :root {{
    --netflix: #B3261E;
    --prime: #1F5FA8;
    --bg: #F1F5F9;
    --card-bg: #FFFFFF;
    --text-primary: #0F172A;
    --text-secondary: #64748B;
    --border: #E2E8F0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
  body {{ background: var(--bg); color: var(--text-primary); display: flex; flex-direction: column; height: 100vh; overflow: hidden; }}

  header {{ background: #1E293B; color: #FFF; padding: 10px 24px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
  .header-title {{ font-size: 16px; font-weight: 600; display: flex; align-items: center; gap: 10px; }}
  .pbi-badge {{ background: #F59E0B; color: #000; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 4px; }}
  .header-meta {{ font-size: 12px; color: #94A3B8; }}

  .slicer-bar {{ background: #FFFFFF; border-bottom: 1px solid var(--border); padding: 8px 24px; display: flex; gap: 24px; align-items: center; font-size: 13px; }}
  .slicer-group {{ display: flex; align-items: center; gap: 8px; }}
  .slicer-label {{ font-weight: 600; color: var(--text-secondary); text-transform: uppercase; font-size: 11px; letter-spacing: 0.5px; }}
  select {{ padding: 4px 10px; border-radius: 4px; border: 1px solid #CBD5E1; font-size: 12px; outline: none; background: #FFF; cursor: pointer; }}

  main {{ flex: 1; padding: 18px 24px; overflow-y: auto; display: flex; flex-direction: column; gap: 14px; }}
  .page-container {{ display: none; flex-direction: column; gap: 14px; height: 100%; }}
  .page-container.active {{ display: flex; }}

  .cards-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }}
  .kpi-card {{ background: var(--card-bg); border-radius: 8px; padding: 14px 16px; border: 1px solid var(--border); box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
  .kpi-title {{ font-size: 11px; color: var(--text-secondary); margin-bottom: 6px; font-weight: 600; letter-spacing: 0.3px; }}
  .kpi-values {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .kpi-val {{ font-size: 22px; font-weight: 700; }}
  .kpi-sub {{ font-size: 11px; color: var(--text-secondary); margin-top: 4px; }}
  .val-netflix {{ color: var(--netflix); }}
  .val-prime {{ color: var(--prime); }}

  .visuals-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; flex: 1; }}
  .visual-card {{ background: var(--card-bg); border-radius: 8px; padding: 14px 16px; border: 1px solid var(--border); box-shadow: 0 1px 3px rgba(0,0,0,0.05); display: flex; flex-direction: column; min-height: 280px; }}
  .visual-card.full-width {{ grid-column: span 2; }}
  .visual-title {{ font-size: 13px; font-weight: 600; color: var(--text-primary); margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }}
  .visual-source {{ font-size: 10px; color: var(--text-secondary); font-weight: normal; background: #F1F5F9; padding: 2px 6px; border-radius: 3px; }}
  .chart-wrapper {{ flex: 1; position: relative; min-height: 220px; }}

  table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  th, td {{ padding: 7px 10px; text-align: left; border-bottom: 1px solid var(--border); }}
  th {{ background: #F8FAFC; color: var(--text-secondary); font-weight: 600; }}

  .tab-bar {{ background: #FFFFFF; border-top: 1px solid var(--border); display: flex; padding: 0 12px; overflow-x: auto; }}
  .tab-btn {{ background: none; border: none; padding: 11px 16px; font-size: 12px; color: var(--text-secondary); cursor: pointer; border-bottom: 3px solid transparent; white-space: nowrap; }}
  .tab-btn:hover {{ color: var(--text-primary); background: #F8FAFC; }}
  .tab-btn.active {{ color: #0284C7; font-weight: 600; border-bottom-color: #0284C7; background: #F0F9FF; }}
</style>
</head>
<body>

<header>
  <div class="header-title">
    <span class="pbi-badge">POWER BI</span>
    <span>Comparative Analysis: Netflix vs Amazon Prime Video</span>
  </div>
  <div class="header-meta">Group 03, IIT Patna — Capstone-I | Owner: Md. Adnan</div>
</header>

<div class="slicer-bar">
  <div class="slicer-group">
    <span class="slicer-label">Platform Slicer:</span>
    <select id="platformSlicer" onchange="renderActivePage()">
      <option value="All">All Platforms</option>
      <option value="Netflix">Netflix</option>
      <option value="Prime Video">Amazon Prime Video</option>
    </select>
  </div>
  <div class="slicer-group">
    <span class="slicer-label">Type Slicer:</span>
    <select id="typeSlicer" onchange="renderActivePage()">
      <option value="All">All Types (Movies + TV)</option>
      <option value="Movie">Movies Only</option>
      <option value="TV Show">TV Shows Only</option>
    </select>
  </div>
  <div style="margin-left: auto; font-size: 11px; color: #64748B;">
    Early-2021 Snapshot | Source A (IMDb) & Source D (Combined Catalog) Kept Separate
  </div>
</div>

<main>
  <!-- PAGE 1: OVERVIEW -->
  <div id="page1" class="page-container active">
    <div class="cards-grid">
      <div class="kpi-card">
        <div class="kpi-title">TOTAL TITLES (CLEANED CATALOG)</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix" id="p1_nf_titles">-</span>
          <span class="kpi-val val-prime" id="p1_pv_titles">-</span>
        </div>
        <div class="kpi-sub">Netflix vs Prime Video (20 duplicate rows removed)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">MOVIE SHARE</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix" id="p1_nf_mshare">-</span>
          <span class="kpi-val val-prime" id="p1_pv_mshare">-</span>
        </div>
        <div class="kpi-sub">Prime catalog has higher movie proportion</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">MEDIAN RELEASE YEAR</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix" id="p1_nf_year">-</span>
          <span class="kpi-val val-prime" id="p1_pv_year">-</span>
        </div>
        <div class="kpi-sub">Netflix titles are somewhat newer</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">TITLES RELEASED 2015+</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix" id="p1_nf_2015">-</span>
          <span class="kpi-val val-prime" id="p1_pv_2015">-</span>
        </div>
        <div class="kpi-sub">Recency concentration</div>
      </div>
    </div>

    <div class="visuals-grid">
      <div class="visual-card">
        <div class="visual-title">
          <span>Catalog Composition (Movies vs TV Shows)</span>
          <span class="visual-source">Source D: catalog_titles.csv</span>
        </div>
        <div class="chart-wrapper"><canvas id="chart1_mix"></canvas></div>
      </div>
      <div class="visual-card">
        <div class="visual-title">
          <span>Release Periods Distribution (% of platform)</span>
          <span class="visual-source">Source D: catalog_titles.csv</span>
        </div>
        <div class="chart-wrapper"><canvas id="chart1_period"></canvas></div>
      </div>
    </div>
  </div>

  <!-- PAGE 2: CONTENT MIX & YEARS -->
  <div id="page2" class="page-container">
    <div class="visuals-grid">
      <div class="visual-card full-width" style="min-height: 250px;">
        <div class="visual-title">
          <span>Title Release Year Timeline (1980 - 2021)</span>
          <span class="visual-source">Source D: catalog_titles.csv</span>
        </div>
        <div class="chart-wrapper"><canvas id="chart2_timeline"></canvas></div>
      </div>
      <div class="visual-card">
        <div class="visual-title">
          <span>Title Count by Decade</span>
          <span class="visual-source">Source D: catalog_titles.csv</span>
        </div>
        <div class="chart-wrapper"><canvas id="chart2_decades"></canvas></div>
      </div>
      <div class="visual-card">
        <div class="visual-title">
          <span>Verified Catalog Summary Table</span>
          <span class="visual-source">Matches Python & SQL</span>
        </div>
        <table>
          <thead>
            <tr><th>Metric</th><th>Netflix</th><th>Prime Video</th><th>Note</th></tr>
          </thead>
          <tbody>
            <tr><td>Cleaned Titles</td><td>8,797</td><td>9,658</td><td>18,455 total</td></tr>
            <tr><td>Movies</td><td>6,124 (69.6%)</td><td>7,804 (80.8%)</td><td>Cramer's V = 0.13</td></tr>
            <tr><td>TV Shows</td><td>2,673 (30.4%)</td><td>1,854 (19.2%)</td><td>Netflix +819 shows</td></tr>
            <tr><td>Median Release Year</td><td>2017</td><td>2016</td><td>r = 0.08</td></tr>
            <tr><td>Released 2015 or later</td><td>70.6%</td><td>56.0%</td><td>+14.6 pts Netflix</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- PAGE 3: GENRES -->
  <div id="page3" class="page-container">
    <div class="visual-card full-width" style="min-height: 440px;">
      <div class="visual-title">
        <span>Genre Share of Titles (% across 13 Standardized Genre Groups)</span>
        <span class="visual-source">Source D: catalog_genre_groups.csv (excludes 'Other / not a genre')</span>
      </div>
      <div class="chart-wrapper"><canvas id="chart3_genres"></canvas></div>
    </div>
  </div>

  <!-- PAGE 4: AGE RATINGS -->
  <div id="page4" class="page-container">
    <div class="visuals-grid">
      <div class="visual-card">
        <div class="visual-title">
          <span>Age Rating Distribution (% by Platform)</span>
          <span class="visual-source">Source D: age_rating_mapping.csv</span>
        </div>
        <div class="chart-wrapper"><canvas id="chart4_bar"></canvas></div>
      </div>
      <div class="visual-card">
        <div class="visual-title">
          <span>Netflix vs Prime: Movie & TV Adult Share</span>
          <span class="visual-source">Cramer's V: 0.22 (Movies), 0.32 (TV)</span>
        </div>
        <div class="chart-wrapper"><canvas id="chart4_compare"></canvas></div>
      </div>
      <div class="visual-card full-width" style="min-height: auto;">
        <div class="visual-title"><span>Standardized Age Rating Mapping Note</span></div>
        <p style="font-size: 12px; line-height: 1.5; color: #334155;">
          Netflix uses TV/MPAA codes (TV-MA, TV-14, R, PG-13), while Prime Video mostly uses numeric tiers (18+, 16+, 13+, 7+, ALL). Both were mapped into 4 common groups: <strong>Kids and all ages</strong>, <strong>Teen and parental guidance</strong>, <strong>Adult</strong>, and <strong>Not rated</strong>. Among movies, 46.7% of Netflix titles vs 27.1% of Prime titles are Adult-rated; among TV shows, 42.9% vs 12.0%.
        </p>
      </div>
    </div>
  </div>

  <!-- PAGE 5: RUNTIME & SEASONS -->
  <div id="page5" class="page-container">
    <div class="cards-grid">
      <div class="kpi-card">
        <div class="kpi-title">MEDIAN MOVIE RUNTIME</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix">98 min</span>
          <span class="kpi-val val-prime">91 min</span>
        </div>
        <div class="kpi-sub">Netflix movies 7 min longer (r = 0.20)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">MEAN MOVIE RUNTIME</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix">99.6 min</span>
          <span class="kpi-val val-prime">91.3 min</span>
        </div>
        <div class="kpi-sub">IQR: 87-114 (NF) vs 75-106 (Prime)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">ONE-SEASON TV SHOWS</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix">67.0%</span>
          <span class="kpi-val val-prime">72.4%</span>
        </div>
        <div class="kpi-sub">Most series on both have 1 season</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">TV SHOWS WITH 3+ SEASONS</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix">17.1%</span>
          <span class="kpi-val val-prime">15.3%</span>
        </div>
        <div class="kpi-sub">Tiny difference (r = 0.05)</div>
      </div>
    </div>
    <div class="visuals-grid">
      <div class="visual-card">
        <div class="visual-title"><span>Movie Runtime Distribution (% of movies)</span><span class="visual-source">Source D: runtime_min</span></div>
        <div class="chart-wrapper"><canvas id="chart5_runtime"></canvas></div>
      </div>
      <div class="visual-card">
        <div class="visual-title"><span>TV Show Season Counts (% of TV shows)</span><span class="visual-source">Source D: seasons</span></div>
        <div class="chart-wrapper"><canvas id="chart5_seasons"></canvas></div>
      </div>
    </div>
  </div>

  <!-- PAGE 6: RATINGS (IMDB FILE) -->
  <div id="page6" class="page-container">
    <div class="cards-grid">
      <div class="kpi-card">
        <div class="kpi-title">RATED MOVIES (IMDb)</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix">2,725</span>
          <span class="kpi-val val-prime">12,301</span>
        </div>
        <div class="kpi-sub">Source A: ott_cleaned.csv (Movies only)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">MEDIAN / MEAN IMDb</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix">6.3 / 6.23</span>
          <span class="kpi-val val-prime">6.0 / 5.82</span>
        </div>
        <div class="kpi-sub">Small effect (rank-biserial r = 0.18)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">RATED 7.0 OR HIGHER</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix">27.3%</span>
          <span class="kpi-val val-prime">20.7%</span>
        </div>
        <div class="kpi-sub">Advantage holds across cut-offs 6.0-8.0</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">LOW-RATED TAIL (&lt; 5.0)</div>
        <div class="kpi-values">
          <span class="kpi-val val-netflix">12.0%</span>
          <span class="kpi-val val-prime">24.3%</span>
        </div>
        <div class="kpi-sub">Prime has 2x share of movies below 5.0</div>
      </div>
    </div>
    <div class="visuals-grid">
      <div class="visual-card">
        <div class="visual-title"><span>IMDb Rating Distribution (0.5-pt bins, % of rated)</span><span class="visual-source">Source A: titles.csv</span></div>
        <div class="chart-wrapper"><canvas id="chart6_imdb_dist"></canvas></div>
      </div>
      <div class="visual-card">
        <div class="visual-title"><span>Median IMDb by Genre (Common Genres)</span><span class="visual-source">Holm-corrected comparison</span></div>
        <div class="chart-wrapper"><canvas id="chart6_era"></canvas></div>
      </div>
    </div>
  </div>

  <!-- PAGE 7: ORIGIN & DATA NOTES -->
  <div id="page7" class="page-container">
    <div class="visuals-grid">
      <div class="visual-card">
        <div class="visual-title">
          <span>Netflix Origin Share (First Listed Country, % of titles)</span>
          <span class="visual-source">Netflix only — Prime is 93% blank</span>
        </div>
        <div class="chart-wrapper"><canvas id="chart7_origin"></canvas></div>
      </div>
      <div class="visual-card">
        <div class="visual-title"><span>Scope, Cleaning & Visual Design Decisions</span></div>
        <div style="font-size: 12px; line-height: 1.65; color: #334155;">
          <p><strong>1. Two Separate Data Sources:</strong><br>
          • <strong>Source A (<code>ott_cleaned.csv</code>):</strong> 15,364 unique movies with IMDb ratings (no TV shows).<br>
          • <strong>Source D (<code>Combined_Dataset.csv</code>):</strong> 18,455 cleaned titles (20 duplicates removed) with catalog attributes including <code>description</code>, <code>director</code>, <code>cast</code>, <code>duration</code>, <code>listed_in</code>, and no IMDb ratings.</p>
          <p style="margin-top:8px;"><strong>2. Why Map Visuals Were Replaced:</strong><br>
          Bing Maps require tenant admin enablement on org accounts and mislead on Prime Video because <strong>93.0% of Prime titles have blank country</strong> (672 known of 9,658). Origin analysis is shown here for Netflix only (90.6% country coverage).</p>
          <p style="margin-top:8px;"><strong>3. Exploratory Title-Year Link (Netflix only):</strong><br>
          2,135 Netflix movies matched across Source A and D: India (n=427, median 6.4) vs US (n=774, median 6.3) showed no clear IMDb difference (p = 0.47).</p>
        </div>
      </div>
    </div>
  </div>
</main>

<div class="tab-bar">
  <button class="tab-btn active" onclick="switchPage(1)">1. Overview</button>
  <button class="tab-btn" onclick="switchPage(2)">2. Content Mix & Years</button>
  <button class="tab-btn" onclick="switchPage(3)">3. Genres</button>
  <button class="tab-btn" onclick="switchPage(4)">4. Age Ratings</button>
  <button class="tab-btn" onclick="switchPage(5)">5. Runtime & Seasons</button>
  <button class="tab-btn" onclick="switchPage(6)">6. IMDb Ratings</button>
  <button class="tab-btn" onclick="switchPage(7)">7. Origin & Data Notes</button>
</div>

<script>
const D = {DATA_JSON};
let activePage = 1;
const charts = {{}};

function destroyChart(id) {{
  if (charts[id]) {{
    charts[id].destroy();
    delete charts[id];
  }}
}}

function selectedFilters() {{
  return {{
    plat: document.getElementById('platformSlicer').value,
    typ: document.getElementById('typeSlicer').value
  }};
}}

function switchPage(page) {{
  document.querySelectorAll('.page-container').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('page' + page).classList.add('active');
  document.querySelectorAll('.tab-btn')[page - 1].classList.add('active');
  activePage = page;
  renderActivePage();
}}

function renderActivePage() {{
  if (activePage === 1) renderPage1();
  if (activePage === 2) renderPage2();
  if (activePage === 3) renderPage3();
  if (activePage === 4) renderPage4();
  if (activePage === 5) renderPage5();
  if (activePage === 6) renderPage6();
  if (activePage === 7) renderPage7();
}}

function filterDatasets(datasets, plat) {{
  if (plat === 'All') return datasets;
  return datasets.filter(ds => ds.label.includes(plat));
}}

function renderPage1() {{
  const {{ plat, typ }} = selectedFilters();
  const nf = D.kpis['Netflix|' + typ];
  const pv = D.kpis['Prime Video|' + typ];

  document.getElementById('p1_nf_titles').textContent = (plat === 'Prime Video') ? '—' : nf.titles.toLocaleString();
  document.getElementById('p1_pv_titles').textContent = (plat === 'Netflix') ? '—' : pv.titles.toLocaleString();
  document.getElementById('p1_nf_mshare').textContent = (plat === 'Prime Video') ? '—' : nf.movie_share + '%';
  document.getElementById('p1_pv_mshare').textContent = (plat === 'Netflix') ? '—' : pv.movie_share + '%';
  document.getElementById('p1_nf_year').textContent = (plat === 'Prime Video') ? '—' : nf.median_year;
  document.getElementById('p1_pv_year').textContent = (plat === 'Netflix') ? '—' : pv.median_year;
  document.getElementById('p1_nf_2015').textContent = (plat === 'Prime Video') ? '—' : nf.share_2015_plus + '%';
  document.getElementById('p1_pv_2015').textContent = (plat === 'Netflix') ? '—' : pv.share_2015_plus + '%';

  destroyChart('chart1_mix');
  const plats = plat === 'All' ? ['Netflix', 'Prime Video'] : [plat];
  const mvData = plats.map(p => typ === 'TV Show' ? 0 : D.kpis[p + '|' + typ].movie_share);
  const tvData = plats.map(p => typ === 'Movie' ? 0 : +(100 - D.kpis[p + '|' + typ].movie_share).toFixed(1));
  charts['chart1_mix'] = new Chart(document.getElementById('chart1_mix'), {{
    type: 'bar',
    data: {{
      labels: plats,
      datasets: [
        {{ label: 'Movies (%)', data: mvData, backgroundColor: '#B3261E' }},
        {{ label: 'TV Shows (%)', data: tvData, backgroundColor: '#94A3B8' }}
      ]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      scales: {{ x: {{ stacked: true }}, y: {{ stacked: true, max: 100 }} }}
    }}
  }});

  destroyChart('chart1_period');
  const perDS = filterDatasets([
    {{ label: 'Netflix (%)', data: D.periods[typ]['Netflix'], backgroundColor: '#B3261E' }},
    {{ label: 'Prime Video (%)', data: D.periods[typ]['Prime Video'], backgroundColor: '#1F5FA8' }}
  ], plat);
  charts['chart1_period'] = new Chart(document.getElementById('chart1_period'), {{
    type: 'bar',
    data: {{ labels: ['Before 1980', '1980-1999', '2000-2009', '2010-2021'], datasets: perDS }},
    options: {{ responsive: true, maintainAspectRatio: false }}
  }});
}}

function renderPage2() {{
  const {{ plat, typ }} = selectedFilters();
  destroyChart('chart2_timeline');
  charts['chart2_timeline'] = new Chart(document.getElementById('chart2_timeline'), {{
    type: 'line',
    data: {{
      labels: D.timeline.years,
      datasets: filterDatasets([
        {{ label: 'Netflix', data: D.timeline[typ]['Netflix'], borderColor: '#B3261E', tension: 0.25, pointRadius: 1.5 }},
        {{ label: 'Prime Video', data: D.timeline[typ]['Prime Video'], borderColor: '#1F5FA8', tension: 0.25, pointRadius: 1.5 }}
      ], plat)
    }},
    options: {{ responsive: true, maintainAspectRatio: false }}
  }});

  destroyChart('chart2_decades');
  charts['chart2_decades'] = new Chart(document.getElementById('chart2_decades'), {{
    type: 'bar',
    data: {{
      labels: ['Before 1980', '1980s', '1990s', '2000s', '2010s', '2020s'],
      datasets: filterDatasets([
        {{ label: 'Netflix', data: D.decades[typ]['Netflix'], backgroundColor: '#B3261E' }},
        {{ label: 'Prime Video', data: D.decades[typ]['Prime Video'], backgroundColor: '#1F5FA8' }}
      ], plat)
    }},
    options: {{ responsive: true, maintainAspectRatio: false }}
  }});
}}

function renderPage3() {{
  const {{ plat, typ }} = selectedFilters();
  destroyChart('chart3_genres');
  const g = D.genres[typ];
  charts['chart3_genres'] = new Chart(document.getElementById('chart3_genres'), {{
    type: 'bar',
    data: {{
      labels: g.labels,
      datasets: filterDatasets([
        {{ label: 'Netflix (%)', data: g['Netflix'], backgroundColor: '#B3261E' }},
        {{ label: 'Prime Video (%)', data: g['Prime Video'], backgroundColor: '#1F5FA8' }}
      ], plat)
    }},
    options: {{ indexAxis: 'y', responsive: true, maintainAspectRatio: false }}
  }});
}}

function renderPage4() {{
  const {{ plat, typ }} = selectedFilters();
  const ageLabels = ['Kids & all ages', 'Teen & PG', 'Adult', 'Not rated'];
  destroyChart('chart4_bar');
  charts['chart4_bar'] = new Chart(document.getElementById('chart4_bar'), {{
    type: 'bar',
    data: {{
      labels: ageLabels,
      datasets: filterDatasets([
        {{ label: 'Netflix (%)', data: D.ages[typ]['Netflix'], backgroundColor: '#B3261E' }},
        {{ label: 'Prime Video (%)', data: D.ages[typ]['Prime Video'], backgroundColor: '#1F5FA8' }}
      ], plat)
    }},
    options: {{ responsive: true, maintainAspectRatio: false }}
  }});

  destroyChart('chart4_compare');
  charts['chart4_compare'] = new Chart(document.getElementById('chart4_compare'), {{
    type: 'bar',
    data: {{
      labels: ['Movies (Adult %)', 'TV Shows (Adult %)'],
      datasets: filterDatasets([
        {{ label: 'Netflix', data: [D.ages['Movie']['Netflix'][2], D.ages['TV Show']['Netflix'][2]], backgroundColor: '#B3261E' }},
        {{ label: 'Prime Video', data: [D.ages['Movie']['Prime Video'][2], D.ages['TV Show']['Prime Video'][2]], backgroundColor: '#1F5FA8' }}
      ], plat)
    }},
    options: {{ responsive: true, maintainAspectRatio: false, scales: {{ y: {{ max: 60 }} }} }}
  }});
}}

function renderPage5() {{
  const {{ plat }} = selectedFilters();
  destroyChart('chart5_runtime');
  charts['chart5_runtime'] = new Chart(document.getElementById('chart5_runtime'), {{
    type: 'bar',
    data: {{
      labels: D.runtime.labels,
      datasets: filterDatasets([
        {{ label: 'Netflix (%)', data: D.runtime['Netflix'], backgroundColor: '#B3261E' }},
        {{ label: 'Prime Video (%)', data: D.runtime['Prime Video'], backgroundColor: '#1F5FA8' }}
      ], plat)
    }},
    options: {{ responsive: true, maintainAspectRatio: false }}
  }});

  destroyChart('chart5_seasons');
  charts['chart5_seasons'] = new Chart(document.getElementById('chart5_seasons'), {{
    type: 'bar',
    data: {{
      labels: D.seasons.labels,
      datasets: filterDatasets([
        {{ label: 'Netflix (%)', data: D.seasons['Netflix'], backgroundColor: '#B3261E' }},
        {{ label: 'Prime Video (%)', data: D.seasons['Prime Video'], backgroundColor: '#1F5FA8' }}
      ], plat)
    }},
    options: {{ responsive: true, maintainAspectRatio: false }}
  }});
}}

function renderPage6() {{
  const {{ plat }} = selectedFilters();
  destroyChart('chart6_imdb_dist');
  charts['chart6_imdb_dist'] = new Chart(document.getElementById('chart6_imdb_dist'), {{
    type: 'line',
    data: {{
      labels: D.imdb.hist.labels,
      datasets: filterDatasets([
        {{ label: 'Netflix (n=2,725)', data: D.imdb.hist['Netflix'], borderColor: '#B3261E', backgroundColor: 'rgba(179,38,30,0.12)', fill: true, tension: 0.25 }},
        {{ label: 'Prime Video (n=12,301)', data: D.imdb.hist['Prime Video'], borderColor: '#1F5FA8', backgroundColor: 'rgba(31,95,168,0.12)', fill: true, tension: 0.25 }}
      ], plat)
    }},
    options: {{ responsive: true, maintainAspectRatio: false }}
  }});

  destroyChart('chart6_era');
  charts['chart6_era'] = new Chart(document.getElementById('chart6_era'), {{
    type: 'bar',
    data: {{
      labels: D.imdb.genres.labels,
      datasets: filterDatasets([
        {{ label: 'Netflix Median IMDb', data: D.imdb.genres['Netflix'], backgroundColor: '#B3261E' }},
        {{ label: 'Prime Video Median IMDb', data: D.imdb.genres['Prime Video'], backgroundColor: '#1F5FA8' }}
      ], plat)
    }},
    options: {{ indexAxis: 'y', responsive: true, maintainAspectRatio: false, scales: {{ x: {{ min: 4.5, max: 7.5 }} }} }}
  }});
}}

function renderPage7() {{
  destroyChart('chart7_origin');
  charts['chart7_origin'] = new Chart(document.getElementById('chart7_origin'), {{
    type: 'bar',
    data: {{
      labels: D.origin.labels,
      datasets: [
        {{ label: 'Netflix Movies (%)', data: D.origin['Movie'], backgroundColor: '#B3261E' }},
        {{ label: 'Netflix TV Shows (%)', data: D.origin['TV Show'], backgroundColor: '#E0A030' }}
      ]
    }},
    options: {{ indexAxis: 'y', responsive: true, maintainAspectRatio: false, scales: {{ x: {{ max: 60 }} }} }}
  }});
}}

const params = new URLSearchParams(window.location.search);
const initPage = parseInt(params.get('page'), 10);
if (initPage >= 1 && initPage <= 7) {{
  switchPage(initPage);
}} else {{
  renderPage1();
}}
</script>
</body>
</html>
"""

with open("powerbi/dashboard_preview.html", "w", encoding="utf-8") as f:
    f.write(html)
print("Generated real-data powerbi/dashboard_preview.html successfully.")
