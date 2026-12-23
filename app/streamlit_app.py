from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Music Streaming Trends Dashboard", layout="wide")


@st.cache_data
def load_data():
    clean_dir = Path(__file__).resolve().parent.parent / "data" / "clean"
    required = ["fact_streams.csv", "dim_users.csv", "dim_tracks.csv", "dim_date.csv"]
    missing = [f for f in required if not (clean_dir / f).exists()]
    if missing:
        return None, missing

    fact = pd.read_csv(clean_dir / "fact_streams.csv")
    users = pd.read_csv(clean_dir / "dim_users.csv")
    tracks = pd.read_csv(clean_dir / "dim_tracks.csv")
    dates = pd.read_csv(clean_dir / "dim_date.csv")

    df = (
        fact.merge(users, on="user_id", how="left")
        .merge(tracks, on="track_id", how="left")
        .merge(dates, on="date_id", how="left")
    )
    df["year_month"] = df["full_date"].astype(str).str.slice(0, 7)
    return df, []


df, missing_files = load_data()

st.title("Music Streaming Trends Analysis Dashboard")
st.caption(
    "Data Source: Cleaned Synthetic Music Streaming Dataset "
    "(`data/clean/fact_streams.csv` joined with `dim_users`, `dim_tracks`, `dim_date`)"
)

if missing_files:
    st.error(
        f"Missing files in data/clean/: {', '.join(missing_files)}. "
        "Run scripts/generate_data.py and scripts/clean_data.py first."
    )
    st.stop()

# Sidebar filters
st.sidebar.header("Filter Streams")
years = st.sidebar.multiselect(
    "Year",
    sorted(df["year"].dropna().unique()),
    default=sorted(df["year"].dropna().unique()),
)
regions = st.sidebar.multiselect(
    "Region",
    sorted(df["region"].dropna().unique()),
    default=sorted(df["region"].dropna().unique()),
)
genres = st.sidebar.multiselect(
    "Genre",
    sorted(df["genre"].dropna().unique()),
    default=sorted(df["genre"].dropna().unique()),
)
tiers = st.sidebar.multiselect(
    "Subscription Tier",
    sorted(df["subscription_tier"].dropna().unique()),
    default=sorted(df["subscription_tier"].dropna().unique()),
)
devices = st.sidebar.multiselect(
    "Device Type",
    sorted(df["device_type"].dropna().unique()),
    default=sorted(df["device_type"].dropna().unique()),
)

filtered = df[
    df["year"].isin(years)
    & df["region"].isin(regions)
    & df["genre"].isin(genres)
    & df["subscription_tier"].isin(tiers)
    & df["device_type"].isin(devices)
]

if filtered.empty:
    st.warning("No records match your selected filters. Please broaden your selection.")
    st.stop()

# 4 KPI Tiles
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Streams", f"{len(filtered):,}")
c2.metric("Active Listeners", f"{filtered['user_id'].nunique():,}")
c3.metric("Skip Rate (%)", f"{filtered['skipped'].mean() * 100:.1f}%")
c4.metric("Total Revenue (USD)", f"${filtered['revenue_usd'].sum():,.2f}")

st.divider()

# 3 Dynamic Charts
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("1. Monthly Streams Trend")
    monthly = filtered.groupby("year_month")["stream_id"].count()
    st.line_chart(monthly, x_label="Month", y_label="Total Streams")

with col_right:
    st.subheader("2. Streams by Genre")
    by_genre = (
        filtered.groupby("genre")["stream_id"].count().sort_values(ascending=False)
    )
    st.bar_chart(by_genre, sort=False, x_label="Genre", y_label="Total Streams")

st.subheader("3. Problem Area: Skip Rate (%) by Genre & Tier")
skip_pivot = (
    filtered.pivot_table(
        index="genre", columns="subscription_tier", values="skipped", aggfunc="mean"
    )
    .mul(100)
    .round(1)
)
color_map = {"Free": "#DC2626", "Premium": "#2563EB"}
chart_colors = [color_map.get(col, "#64748B") for col in skip_pivot.columns]
st.bar_chart(
    skip_pivot,
    stack=False,
    color=chart_colors,
    x_label="Genre",
    y_label="Skip Rate (%)",
)