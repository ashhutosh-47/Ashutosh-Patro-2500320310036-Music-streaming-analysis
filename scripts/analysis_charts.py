import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")  # Saves PNGs cleanly without opening GUI windows
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# ASSUMPTION 1: A "completed listen" is defined as listen_duration_sec / duration_sec >= 0.75.
# ASSUMPTION 2: Revenue figures represent modeled per-stream royalties/ad revenue in USD.
# ASSUMPTION 3: Cleaned "Unknown" categories are retained in KPI totals for full audit reconciliation.

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "clean"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

# Load & join cleaned tables
fact = pd.read_csv(CLEAN_DIR / "fact_streams.csv")
users = pd.read_csv(CLEAN_DIR / "dim_users.csv")
tracks = pd.read_csv(CLEAN_DIR / "dim_tracks.csv")
dates = pd.read_csv(CLEAN_DIR / "dim_date.csv")

df = (
    fact.merge(users, on="user_id", how="left")
        .merge(tracks, on="track_id", how="left")
        .merge(dates, on="date_id", how="left")
)
df["year_month"] = df["full_date"].astype(str).str.slice(0, 7)
df["completion_ratio"] = df["listen_duration_sec"] / df["duration_sec"]

# Compute KPIs
kpis = {
    "total_streams": int(len(df)),
    "unique_active_users": int(df["user_id"].nunique()),
    "total_revenue_usd": round(float(df["revenue_usd"].sum()), 2),
    "avg_listen_duration_sec": round(float(df["listen_duration_sec"].mean()), 2),
    "skip_rate_pct": round(float(df["skipped"].mean() * 100), 2),
    "avg_completion_pct": round(float(df["completion_ratio"].mean() * 100), 2),
    "premium_stream_share_pct": round(float((df["subscription_tier"] == "Premium").mean() * 100), 2),
}

with open(REPORTS_DIR / "kpis.json", "w", encoding="utf-8") as f:
    json.dump(kpis, f, indent=2)
print("Saved reports/kpis.json:", kpis)

# Chart 1: Monthly Streams Trend
monthly = df.groupby("year_month")["stream_id"].count().reset_index(name="streams")
plt.figure(figsize=(11, 5))
sns.lineplot(data=monthly, x="year_month", y="streams", marker="o", color="#1D4ED8", linewidth=2.2)
plt.title("Monthly Music Streaming Volume (2024-2025)", fontsize=14, fontweight="bold")
plt.xlabel("Month (YYYY-MM)")
plt.ylabel("Total Streams")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(CHARTS_DIR / "1_monthly_trend.png", dpi=150)
plt.close()

# Chart 2: Streams by Region
reg = df.groupby("region")["stream_id"].count().sort_values(ascending=False).reset_index(name="streams")
plt.figure(figsize=(9, 5))
sns.barplot(data=reg, x="streams", y="region", color="#0F766E")
plt.title("Total Streams by Geographic Region", fontsize=14, fontweight="bold")
plt.xlabel("Total Streams")
plt.ylabel("Region")
plt.tight_layout()
plt.savefig(CHARTS_DIR / "2_streams_by_region.png", dpi=150)
plt.close()

# Chart 3: Streams by Music Genre (Category)
gen = df.groupby("genre")["stream_id"].count().sort_values(ascending=False).reset_index(name="streams")
plt.figure(figsize=(9, 5))
sns.barplot(data=gen, x="genre", y="streams", color="#4F46E5")
plt.title("Total Streams by Music Genre", fontsize=14, fontweight="bold")
plt.xlabel("Genre")
plt.ylabel("Total Streams")
plt.tight_layout()
plt.savefig(CHARTS_DIR / "3_streams_by_genre.png", dpi=150)
plt.close()

# Chart 4: Problem Area - Skip Rate (%) by Genre and Subscription Tier
prob = (
    df.groupby(["genre", "subscription_tier"])["skipped"]
      .mean().mul(100).reset_index(name="skip_rate_pct")
)
plt.figure(figsize=(10, 5.5))
sns.barplot(
    data=prob,
    x="genre",
    y="skip_rate_pct",
    hue="subscription_tier",
    palette={"Free": "#DC2626", "Premium": "#2563EB"},
)
plt.axhline(30, color="black", linestyle="--", linewidth=1, label="30% Alert Threshold")
plt.title("Problem Area: Skip Rate (%) by Genre and Subscription Tier", fontsize=14, fontweight="bold")
plt.xlabel("Genre")
plt.ylabel("Skip Rate (%)")
plt.legend(title="Subscription Tier")
plt.tight_layout()
plt.savefig(CHARTS_DIR / "4_problem_area_skip_rate.png", dpi=150)
plt.close()

print("Saved all 4 charts in reports/charts/!")