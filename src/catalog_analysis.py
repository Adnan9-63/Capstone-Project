"""
Catalog analysis on Alka's Combined_Dataset.csv (Netflix vs Amazon Prime Video):
movies vs TV shows, release years, genres, age ratings, runtime, TV seasons, and country origin.

Run from the repository root (after python src/clean_catalog.py):
    python src/catalog_analysis.py
Writes summary CSVs in outputs/catalog/ and figures in outputs/catalog/figures/.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "outputs/catalog"
os.makedirs(OUT + "/figures", exist_ok=True)
T = pd.read_csv("data/processed/catalog_titles.csv")
GG = pd.read_csv("data/processed/catalog_genre_groups.csv")

PL = ["Netflix", "Prime Video"]
COL = {"Netflix": "#B3261E", "Prime Video": "#1F5FA8"}
ORDER = ["Before 1980", "1980-1999", "2000-2009", "2010-2021"]
AGE = ["Kids and all ages", "Teen and parental guidance", "Adult", "Not rated"]
ORIG = ["India", "United States", "Other", "Unknown"]

# 1. Platform overview (counts, shares, median year, runtime, TV seasons, country filled)
summary_rows = []
for pl in PL:
    sub = T[T["platform"] == pl]
    mv = sub[(sub["type"] == "Movie") & sub["runtime_min"].notna()]
    tv = sub[(sub["type"] == "TV Show") & sub["seasons"].notna()]
    n_movies = int((sub["type"] == "Movie").sum())
    n_tv = int((sub["type"] == "TV Show").sum())
    summary_rows.append({
        "platform": pl,
        "total_titles": int(len(sub)),
        "movies": n_movies,
        "tv_shows": n_tv,
        "movie_pct": round(n_movies / len(sub) * 100, 1),
        "tv_show_pct": round(n_tv / len(sub) * 100, 1),
        "median_release_year": int(sub["release_year"].median()),
        "pct_2015_or_newer": round(float((sub["release_year"] >= 2015).mean() * 100), 1),
        "median_movie_runtime_min": int(mv["runtime_min"].median()),
        "pct_one_season_tv": round(float((tv["seasons"] == 1).mean() * 100), 1),
        "pct_country_known": round(float(sub["country_known"].mean() * 100), 1),
    })
summary_df = pd.DataFrame(summary_rows)
summary_df.to_csv(OUT + "/catalog_summary.csv", index=False)

# 2. Release periods
per = pd.crosstab(T["platform"], T["release_period"], normalize="index")[ORDER] * 100
per.round(1).to_csv(OUT + "/release_period_share.csv")

# 3. Genres (13 mapped groups)
den = T.groupby(["platform", "type"]).size()
gs = GG.groupby(["platform", "type", "genre_group"]).size().reset_index(name="titles")
gs["share_pct"] = [round(r.titles / den[(r.platform, r.type)] * 100, 1) for r in gs.itertuples()]
gs.to_csv(OUT + "/genre_group_share.csv", index=False)

# 4. Age rating bands
ag = T.groupby(["platform", "type", "age_group"]).size().reset_index(name="titles")
ag["share_pct"] = [round(r.titles / den[(r.platform, r.type)] * 100, 1) for r in ag.itertuples()]
ag.to_csv(OUT + "/age_group_share.csv", index=False)

# 5. Country origin (first listed country)
og = T.groupby(["platform", "type", "origin_group"]).size().reset_index(name="titles")
og["share_pct"] = [round(r.titles / den[(r.platform, r.type)] * 100, 1) for r in og.itertuples()]
og.to_csv(OUT + "/origin_share.csv", index=False)

# 6. Charts used in presentation
plt.rcParams.update({"font.family": "serif", "font.size": 10})
def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)

# Fig 1: Movies vs TV share
fig, ax = plt.subplots(figsize=(6.2, 2.4))
for i, pl in enumerate(PL):
    m = summary_df.loc[summary_df["platform"] == pl, "movie_pct"].iloc[0]
    ax.barh(i, m, color=COL[pl], alpha=0.8)
    ax.barh(i, 100 - m, left=m, color="#B8BEC4")
    ax.text(m / 2, i, f"Movies {m:.0f}%", ha="center", va="center", color="white", fontsize=9)
    ax.text(m + (100 - m) / 2, i, f"TV {100 - m:.0f}%", ha="center", va="center", fontsize=9)
ax.set_yticks([0, 1])
ax.set_yticklabels(PL)
ax.set_xlim(0, 100)
ax.set_xlabel("Share of titles (%)")
clean(ax)
fig.tight_layout()
fig.savefig(OUT + "/figures/fig1_type_mix.png", dpi=200)
plt.close(fig)

# Fig 3: Genre comparison across Movies & TV Shows
REAL = [g for g in gs["genre_group"].unique() if g != "Other / not a genre"]
fig, axes = plt.subplots(1, 2, figsize=(9, 4.4), sharey=True)
for ax, t in zip(axes, ["Movie", "TV Show"]):
    sub = gs[(gs["type"] == t) & gs["genre_group"].isin(REAL)].pivot(
        index="genre_group", columns="platform", values="share_pct"
    ).reindex(REAL).fillna(0)
    sub = sub.loc[sub.sum(axis=1).sort_values().index]
    y = np.arange(len(sub))
    for j, pl in enumerate(PL):
        ax.barh(y + (j - 0.5) * 0.38, sub[pl], 0.38, color=COL[pl], alpha=0.8, label=pl)
    ax.set_yticks(y)
    ax.set_yticklabels(sub.index)
    ax.set_title(t + "s")
    ax.set_xlabel("Share of titles with the genre (%)")
    clean(ax)
axes[0].legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(OUT + "/figures/fig3_genres.png", dpi=200)
plt.close(fig)

# Fig 4: Age rating bands across Movies & TV Shows
AC = ["#7BAE7F", "#E0B050", "#B3261E", "#B8BEC4"]
ag_lookup = {(r.platform, r.type, r.age_group): r.share_pct for r in ag.itertuples()}
fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.2), sharey=True)
for ax, t in zip(axes, ["Movie", "TV Show"]):
    for i, pl in enumerate(PL):
        left = 0
        for k, c in zip(AGE, AC):
            s = ag_lookup.get((pl, t, k), 0)
            ax.barh(i, s, left=left, color=c, label=k if i == 0 and t == "Movie" else None)
            left += s
    ax.set_yticks([0, 1])
    ax.set_yticklabels(PL)
    ax.set_xlim(0, 100)
    ax.set_title(t + "s")
    ax.set_xlabel("Share of titles (%)")
    clean(ax)
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=4, frameon=False, fontsize=8)
fig.tight_layout(rect=(0, 0.1, 1, 1))
fig.savefig(OUT + "/figures/fig4_age_groups.png", dpi=200)
plt.close(fig)

# Fig 6: Netflix country origin
fig, ax = plt.subplots(figsize=(6.0, 2.8))
og_lookup = {(r.platform, r.type, r.origin_group): r.share_pct for r in og.itertuples()}
for i, t in enumerate(["Movie", "TV Show"]):
    left = 0
    for o, c in zip(ORIG, ["#E0A030", "#1F5FA8", "#7BAE7F", "#B8BEC4"]):
        s = og_lookup.get(("Netflix", t, o), 0)
        ax.barh(i, s, left=left, color=c, label=o if i == 0 else None)
        left += s
ax.set_yticks([0, 1])
ax.set_yticklabels(["Netflix movies", "Netflix TV shows"])
ax.set_xlim(0, 100)
ax.set_xlabel("Share of titles (%), first listed country")
ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.28))
clean(ax)
fig.tight_layout()
fig.savefig(OUT + "/figures/fig6_netflix_origin.png", dpi=200, bbox_inches="tight")
plt.close(fig)

print("=== Combined_Dataset.csv: Catalog Summary ===")
print(summary_df.to_string(index=False))
print("\n=== Age Group Shares (%) ===")
print(ag.to_string(index=False))
