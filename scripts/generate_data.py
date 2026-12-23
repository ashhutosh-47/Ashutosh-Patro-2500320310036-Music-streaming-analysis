import random
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# 1. dim_date (2024-01-01 to 2025-12-31)
dates = pd.date_range(start="2024-01-01", end="2025-12-31", freq="D")
dim_date = pd.DataFrame({
    "date_id": dates.strftime("%Y%m%d").astype(int),
    "full_date": dates.strftime("%Y-%m-%d"),
    "year": dates.year,
    "month": dates.month,
    "month_name": dates.strftime("%b"),
    "quarter": "Q" + dates.quarter.astype(str),
    "day_of_week": dates.strftime("%A"),
    "is_weekend": dates.dayofweek.isin([5, 6]).astype(int),
})

# 2. dim_users (500 users)
n_users = 500
regions = ["North America", "Europe", "Asia-Pacific", "Latin America", "Middle East & Africa"]
region_weights = [0.30, 0.25, 0.25, 0.12, 0.08]
age_groups = ["18-24", "25-34", "35-44", "45-54", "55+"]
tiers = ["Free", "Premium"]

dim_users = pd.DataFrame({
    "user_id": [f"U{i:04d}" for i in range(1, n_users + 1)],
    "age_group": np.random.choice(age_groups, size=n_users, p=[0.32, 0.33, 0.18, 0.11, 0.06]),
    "region": np.random.choice(regions, size=n_users, p=region_weights),
    "subscription_tier": np.random.choice(tiers, size=n_users, p=[0.55, 0.45]),
    "signup_date": pd.to_datetime(
        np.random.choice(pd.date_range("2022-01-01", "2024-06-01"), size=n_users)
    ).strftime("%Y-%m-%d"),
})

# Inject issues into dim_users
idx_missing_reg = np.random.choice(dim_users.index, size=20, replace=False)
dim_users.loc[idx_missing_reg, "region"] = np.nan

idx_messy_reg = np.random.choice(dim_users.index.difference(idx_missing_reg), size=25, replace=False)
dim_users.loc[idx_messy_reg, "region"] = dim_users.loc[idx_messy_reg, "region"].str.lower() + " "

idx_messy_tier = np.random.choice(dim_users.index, size=25, replace=False)
dim_users.loc[idx_messy_tier, "subscription_tier"] = " " + dim_users.loc[idx_messy_tier, "subscription_tier"].str.upper()

# 3. dim_tracks (200 tracks across 30 artists & 6 genres)
n_tracks = 200
genres = ["Pop", "Hip-Hop", "Indie", "Electronic", "Rock", "Classical"]
artists = [f"Artist_{i:02d}" for i in range(1, 31)]
artist_weights = np.linspace(3.0, 0.5, len(artists))
artist_weights /= artist_weights.sum()

dim_tracks = pd.DataFrame({
    "track_id": [f"T{i:04d}" for i in range(1, n_tracks + 1)],
    "track_name": [f"Track_{i:04d}" for i in range(1, n_tracks + 1)],
    "artist_name": np.random.choice(artists, size=n_tracks, p=artist_weights),
    "genre": np.random.choice(genres, size=n_tracks, p=[0.26, 0.22, 0.16, 0.15, 0.13, 0.08]),
    "duration_sec": np.random.randint(140, 320, size=n_tracks),
    "release_year": np.random.randint(2015, 2026, size=n_tracks),
})

# Inject issues into dim_tracks
idx_missing_genre = np.random.choice(dim_tracks.index, size=8, replace=False)
dim_tracks.loc[idx_missing_genre, "genre"] = np.nan

idx_messy_genre = np.random.choice(dim_tracks.index.difference(idx_missing_genre), size=15, replace=False)
dim_tracks.loc[idx_messy_genre, "genre"] = " " + dim_tracks.loc[idx_messy_genre, "genre"].str.upper() + " "

idx_bad_year = np.random.choice(dim_tracks.index, size=5, replace=False)
dim_tracks.loc[idx_bad_year, "release_year"] = 2099

# 4. fact_streams (10,000 rows + 150 duplicates)
n_streams = 10000
date_weights = np.linspace(0.7, 1.5, len(dim_date))
date_weights /= date_weights.sum()
sampled_dates = np.random.choice(dim_date["date_id"].values, size=n_streams, p=date_weights)

sampled_users = np.random.choice(dim_users["user_id"].values, size=n_streams)
sampled_tracks = np.random.choice(dim_tracks["track_id"].values, size=n_streams)
devices = np.random.choice(["Mobile", "Desktop", "Smart Speaker", "Web"], size=n_streams, p=[0.58, 0.20, 0.12, 0.10])

user_tier_map = dim_users.set_index("user_id")["subscription_tier"].str.strip().str.title().to_dict()
track_dur_map = dim_tracks.set_index("track_id")["duration_sec"].to_dict()
track_genre_map = dim_tracks.set_index("track_id")["genre"].fillna("Pop").str.strip().str.title().to_dict()

listen_durs = []
skips = []
revenues = []

for u, t, d in zip(sampled_users, sampled_tracks, devices):
    tier = user_tier_map[u]
    dur = track_dur_map[t]
    genre = track_genre_map[t]

    skip_prob = 0.16
    if tier == "Free":
        skip_prob += 0.15
    if d == "Mobile":
        skip_prob += 0.06
    if genre in ["Electronic", "Hip-Hop"]:
        skip_prob += 0.08

    is_skip = int(np.random.rand() < skip_prob)
    if is_skip:
        listen_sec = round(np.random.uniform(5, 29), 1)
    else:
        listen_sec = round(np.random.uniform(dur * 0.55, dur), 1)

    rev = 0.0045 if tier == "Premium" else 0.0015
    if is_skip:
        rev *= 0.3
    rev = round(rev * np.random.uniform(0.9, 1.1), 5)

    listen_durs.append(listen_sec)
    skips.append(is_skip)
    revenues.append(rev)

fact_streams = pd.DataFrame({
    "stream_id": [f"S{i:06d}" for i in range(1, n_streams + 1)],
    "user_id": sampled_users,
    "track_id": sampled_tracks,
    "date_id": sampled_dates,
    "device_type": devices,
    "listen_duration_sec": listen_durs,
    "skipped": skips,
    "revenue_usd": revenues,
})

# Inject issues into fact_streams
idx_miss_dev = np.random.choice(fact_streams.index, size=250, replace=False)
fact_streams.loc[idx_miss_dev, "device_type"] = np.nan

idx_messy_dev = np.random.choice(fact_streams.index.difference(idx_miss_dev), size=300, replace=False)
fact_streams.loc[idx_messy_dev, "device_type"] = fact_streams.loc[idx_messy_dev, "device_type"].str.lower() + " "

idx_miss_dur = np.random.choice(fact_streams.index, size=220, replace=False)
fact_streams.loc[idx_miss_dur, "listen_duration_sec"] = np.nan

idx_neg_dur = np.random.choice(fact_streams.index.difference(idx_miss_dur), size=80, replace=False)
fact_streams.loc[idx_neg_dur, "listen_duration_sec"] = -25.0

idx_huge_dur = np.random.choice(fact_streams.index.difference(idx_miss_dur).difference(idx_neg_dur), size=60, replace=False)
fact_streams.loc[idx_huge_dur, "listen_duration_sec"] = 9999.0

idx_neg_rev = np.random.choice(fact_streams.index, size=45, replace=False)
fact_streams.loc[idx_neg_rev, "revenue_usd"] = -0.05

# Append 150 exact duplicate rows
dups = fact_streams.sample(n=150, random_state=SEED)
fact_streams = pd.concat([fact_streams, dups], ignore_index=True)

# Save raw CSVs
dim_date.to_csv(RAW_DIR / "dim_date.csv", index=False)
dim_users.to_csv(RAW_DIR / "dim_users.csv", index=False)
dim_tracks.to_csv(RAW_DIR / "dim_tracks.csv", index=False)
fact_streams.to_csv(RAW_DIR / "fact_streams.csv", index=False)

print(f"Raw CSVs generated in: {RAW_DIR}")
print(f"  dim_date: {len(dim_date)} | dim_users: {len(dim_users)} | dim_tracks: {len(dim_tracks)} | fact_streams: {len(fact_streams)}")