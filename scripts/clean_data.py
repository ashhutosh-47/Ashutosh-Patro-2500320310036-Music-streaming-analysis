from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "clean"
REPORTS_DIR = BASE_DIR / "reports"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

log_entries = []

def log_fix(issue: str, rule_applied: str, rows_affected: int):
    log_entries.append({
        "issue": issue,
        "rule_applied": rule_applied,
        "rows_affected": int(rows_affected),
    })

# Load raw files
dim_date = pd.read_csv(RAW_DIR / "dim_date.csv")
dim_users = pd.read_csv(RAW_DIR / "dim_users.csv")
dim_tracks = pd.read_csv(RAW_DIR / "dim_tracks.csv")
fact_streams = pd.read_csv(RAW_DIR / "fact_streams.csv")

# --- 1. Clean dim_users ---
region_map = {
    "north america": "North America",
    "europe": "Europe",
    "asia-pacific": "Asia-Pacific",
    "latin america": "Latin America",
    "middle east & africa": "Middle East & Africa",
}
missing_reg = dim_users["region"].isna().sum()
dim_users["region"] = dim_users["region"].fillna("Unknown")
log_fix("Missing user region", "Imputed NULL region with 'Unknown'", missing_reg)

orig_reg = dim_users["region"].copy()
dim_users["region"] = dim_users["region"].str.strip().str.lower().map(region_map).fillna(dim_users["region"].str.strip())
log_fix("Inconsistent region casing/spaces", "Trimmed whitespace and mapped to canonical region names", (orig_reg != dim_users["region"]).sum())

orig_tier = dim_users["subscription_tier"].copy()
dim_users["subscription_tier"] = dim_users["subscription_tier"].str.strip().str.title()
log_fix("Inconsistent subscription_tier text", "Trimmed whitespace and standardized to Title Case", (orig_tier != dim_users["subscription_tier"]).sum())

# --- 2. Clean dim_tracks ---
genre_map = {
    "pop": "Pop",
    "hip-hop": "Hip-Hop",
    "indie": "Indie",
    "electronic": "Electronic",
    "rock": "Rock",
    "classical": "Classical",
}
missing_genre = dim_tracks["genre"].isna().sum()
dim_tracks["genre"] = dim_tracks["genre"].fillna("Unknown")
log_fix("Missing track genre", "Imputed NULL genre with 'Unknown'", missing_genre)

orig_genre = dim_tracks["genre"].copy()
dim_tracks["genre"] = dim_tracks["genre"].str.strip().str.lower().map(genre_map).fillna(dim_tracks["genre"].str.strip())
log_fix("Inconsistent genre casing/spaces", "Trimmed whitespace and mapped to canonical genre names", (orig_genre != dim_tracks["genre"]).sum())

bad_year_mask = (dim_tracks["release_year"] > 2025) | (dim_tracks["release_year"] < 1950)
median_year = int(dim_tracks.loc[~bad_year_mask, "release_year"].median())
dim_tracks.loc[bad_year_mask, "release_year"] = median_year
log_fix("Invalid track release_year (>2025)", f"Replaced out-of-range release_year with median ({median_year})", bad_year_mask.sum())

# --- 3. Clean fact_streams ---
dup_mask = fact_streams.duplicated(subset=["stream_id"], keep="first")
dup_count = dup_mask.sum()
fact_streams = fact_streams.loc[~dup_mask].copy()
log_fix("Duplicate stream_id rows", "Dropped exact duplicate stream_id keeping first occurrence", dup_count)

missing_dev = fact_streams["device_type"].isna().sum()
fact_streams["device_type"] = fact_streams["device_type"].fillna("Unknown")
log_fix("Missing device_type", "Imputed NULL device_type with 'Unknown'", missing_dev)

orig_dev = fact_streams["device_type"].copy()
fact_streams["device_type"] = fact_streams["device_type"].str.strip().str.title()
log_fix("Inconsistent device_type casing/spaces", "Trimmed whitespace and standardized to Title Case", (orig_dev != fact_streams["device_type"]).sum())

track_dur_lookup = dim_tracks.set_index("track_id")["duration_sec"]
max_dur = fact_streams["track_id"].map(track_dur_lookup)

miss_dur_mask = fact_streams["listen_duration_sec"].isna()
valid_durs = fact_streams.loc[(fact_streams["listen_duration_sec"] >= 0) & (fact_streams["listen_duration_sec"] <= max_dur)]
medians_by_skip = valid_durs.groupby("skipped")["listen_duration_sec"].median().to_dict()

fact_streams.loc[miss_dur_mask, "listen_duration_sec"] = (
    fact_streams.loc[miss_dur_mask, "skipped"].map(medians_by_skip).round(1)
)
log_fix("Missing listen_duration_sec", "Imputed NULL duration with median by skipped status", miss_dur_mask.sum())

neg_dur_mask = fact_streams["listen_duration_sec"] < 0
fact_streams.loc[neg_dur_mask, "listen_duration_sec"] = (
    fact_streams.loc[neg_dur_mask, "skipped"].map(medians_by_skip).round(1)
)
log_fix("Negative listen_duration_sec", "Replaced negative durations with median by skipped status", neg_dur_mask.sum())

over_dur_mask = fact_streams["listen_duration_sec"] > max_dur
fact_streams.loc[over_dur_mask, "listen_duration_sec"] = max_dur[over_dur_mask].astype(float)
log_fix("listen_duration_sec > track duration", "Capped excessive listen_duration_sec to track duration_sec", over_dur_mask.sum())

neg_rev_mask = fact_streams["revenue_usd"] < 0
fact_streams.loc[neg_rev_mask, "revenue_usd"] = 0.0
log_fix("Negative revenue_usd", "Replaced negative revenue_usd with 0.0", neg_rev_mask.sum())

# Save cleaned CSVs & quality log
dim_date.to_csv(CLEAN_DIR / "dim_date.csv", index=False)
dim_users.to_csv(CLEAN_DIR / "dim_users.csv", index=False)
dim_tracks.to_csv(CLEAN_DIR / "dim_tracks.csv", index=False)
fact_streams.to_csv(CLEAN_DIR / "fact_streams.csv", index=False)

qa_log = pd.DataFrame(log_entries)
qa_log.to_csv(REPORTS_DIR / "data_quality_log.csv", index=False)

print(f"Cleaned CSVs saved in: {CLEAN_DIR}")
print(qa_log.to_string(index=False))