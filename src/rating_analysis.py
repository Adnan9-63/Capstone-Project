"""
IMDb rating comparison: Netflix vs Amazon Prime Video (unique movie records).

Run from the repository root:
    python src/rating_analysis.py
Writes summary CSV tables (outputs/imdb_*.csv) and outputs/figures/fig1_rating_histogram.png
"""
import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CSV = sys.argv[1] if len(sys.argv) > 1 else "data/raw/ott_cleaned.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "outputs"
os.makedirs(os.path.join(OUT, "figures"), exist_ok=True)
HIGH = 7.0

raw = pd.read_csv(CSV)
raw = raw.drop(columns=[c for c in raw.columns if c.startswith("Unnamed")], errors="ignore")
raw["platform"] = np.where(raw["Netflix"] == 1, "Netflix", "Prime Video")
raw["imdb"] = pd.to_numeric(raw["IMDb"], errors="coerce").replace(0, np.nan)

# One record per platform, title, and release year
titles = (
    raw.groupby(["platform", "Title", "Year"], as_index=False)
       .agg(imdb=("imdb", "first"))
)

def era(y):
    if y < 1980:
        return "Before 1980"
    if y < 2000:
        return "1980-1999"
    if y < 2010:
        return "2000-2009"
    return "2010-2021"

titles["era"] = titles["Year"].apply(era)
ERAS = ["Before 1980", "1980-1999", "2000-2009", "2010-2021"]

# 1. Platform summary table
summary_rows = []
for pl in ["Netflix", "Prime Video"]:
    sub = titles[titles["platform"] == pl]
    scores = sub["imdb"].dropna()
    summary_rows.append({
        "platform": pl,
        "total_movies": int(len(sub)),
        "rated_movies": int(len(scores)),
        "missing_imdb": int(len(sub) - len(scores)),
        "median_imdb": round(float(scores.median()), 2),
        "mean_imdb": round(float(scores.mean()), 2),
        "pct_6_or_higher": round(float((scores >= 6.0).mean() * 100), 1),
        "pct_6_5_or_higher": round(float((scores >= 6.5).mean() * 100), 1),
        "pct_7_or_higher": round(float((scores >= HIGH).mean() * 100), 1),
        "pct_7_5_or_higher": round(float((scores >= 7.5).mean() * 100), 1),
        "pct_8_or_higher": round(float((scores >= 8.0).mean() * 100), 1),
        "pct_below_5": round(float((scores < 5.0).mean() * 100), 1),
    })
summary_df = pd.DataFrame(summary_rows)
summary_df.to_csv(os.path.join(OUT, "imdb_summary.csv"), index=False)

# 2. Release period comparison
era_rows = []
for e in ERAS:
    row = {"release_period": e}
    for pl, tag in [("Netflix", "netflix"), ("Prime Video", "prime")]:
        scores = titles[(titles["platform"] == pl) & (titles["era"] == e)]["imdb"].dropna()
        row[f"{tag}_rated"] = int(len(scores))
        row[f"{tag}_median"] = round(float(scores.median()), 2) if len(scores) else None
        row[f"{tag}_mean"] = round(float(scores.mean()), 2) if len(scores) else None
        row[f"{tag}_pct_7_plus"] = round(float((scores >= HIGH).mean() * 100), 1) if len(scores) else None
    era_rows.append(row)
era_df = pd.DataFrame(era_rows)
era_df.to_csv(os.path.join(OUT, "imdb_by_era.csv"), index=False)

# 3. Genre-wise comparison (genres present on both platforms)
g_df = raw[["platform", "Title", "Year", "Genre", "imdb"]].drop_duplicates(["platform", "Title", "Year", "Genre"])
common_genres = sorted(set(g_df[g_df["platform"] == "Netflix"]["Genre"]) & set(g_df[g_df["platform"] == "Prime Video"]["Genre"]))
genre_rows = []
for gen in common_genres:
    gn = g_df[(g_df["platform"] == "Netflix") & (g_df["Genre"] == gen)]["imdb"].dropna()
    gp = g_df[(g_df["platform"] == "Prime Video") & (g_df["Genre"] == gen)]["imdb"].dropna()
    genre_rows.append({
        "genre": gen,
        "netflix_movies": int(len(gn)),
        "netflix_median": round(float(gn.median()), 2),
        "prime_movies": int(len(gp)),
        "prime_median": round(float(gp.median()), 2),
    })
genre_df = pd.DataFrame(genre_rows)
genre_df.to_csv(os.path.join(OUT, "imdb_by_genre.csv"), index=False)

# 4. Shared movies check
both_counts = titles.groupby(["Title", "Year"])["platform"].nunique()
shared_idx = both_counts[both_counts > 1].index
pv = (
    titles.set_index(["Title", "Year"])
          .loc[shared_idx]
          .reset_index()
          .pivot_table(index=["Title", "Year"], columns="platform", values="imdb", aggfunc="first")
)
same_pct = round(float((pv["Netflix"] == pv["Prime Video"]).mean() * 100), 1)

# 5. Distribution chart used in report & presentation
plt.rcParams.update({"font.family": "serif", "font.size": 10})
COL = {"Netflix": "#B3261E", "Prime Video": "#1F5FA8"}
bins = np.arange(0, 10.5, 0.5)
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for pl in ["Netflix", "Prime Video"]:
    s = titles[titles["platform"] == pl]["imdb"].dropna()
    ax.hist(s, bins=bins, density=True, alpha=0.55, color=COL[pl], label=f"{pl} (n = {len(s)})")
ax.axvline(HIGH, color="black", ls="--", lw=1)
ax.set_xlabel("IMDb rating")
ax.set_ylabel("Share of titles (density)")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "figures", "fig1_rating_histogram.png"), dpi=200)
plt.close(fig)

print("=== Source A: Platform Summary ===")
print(summary_df.to_string(index=False))
print(f"\nShared rated movies: {len(pv)} ({same_pct}% identical score on both platforms)")
print("\n=== Source A: By Release Period ===")
print(era_df.to_string(index=False))
print("\n=== Source A: By Common Genre ===")
print(genre_df.to_string(index=False))
