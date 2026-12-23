PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_streams;
DROP TABLE IF EXISTS dim_users;
DROP TABLE IF EXISTS dim_tracks;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_users (
    user_id           TEXT PRIMARY KEY,
    age_group         TEXT NOT NULL,
    region            TEXT NOT NULL,
    subscription_tier TEXT NOT NULL CHECK (subscription_tier IN ('Free', 'Premium')),
    signup_date       TEXT NOT NULL
);

CREATE TABLE dim_tracks (
    track_id     TEXT PRIMARY KEY,
    track_name   TEXT NOT NULL,
    artist_name  TEXT NOT NULL,
    genre        TEXT NOT NULL,
    duration_sec INTEGER NOT NULL CHECK (duration_sec > 0),
    release_year INTEGER NOT NULL CHECK (release_year BETWEEN 1950 AND 2025)
);

CREATE TABLE dim_date (
    date_id     INTEGER PRIMARY KEY,
    full_date   TEXT NOT NULL UNIQUE,
    year        INTEGER NOT NULL,
    month       INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name  TEXT NOT NULL,
    quarter     TEXT NOT NULL CHECK (quarter IN ('Q1', 'Q2', 'Q3', 'Q4')),
    day_of_week TEXT NOT NULL,
    is_weekend  INTEGER NOT NULL CHECK (is_weekend IN (0, 1))
);

CREATE TABLE fact_streams (
    stream_id           TEXT PRIMARY KEY,
    user_id             TEXT NOT NULL,
    track_id            TEXT NOT NULL,
    date_id             INTEGER NOT NULL,
    device_type         TEXT NOT NULL,
    listen_duration_sec REAL NOT NULL CHECK (listen_duration_sec >= 0),
    skipped             INTEGER NOT NULL CHECK (skipped IN (0, 1)),
    revenue_usd         REAL NOT NULL CHECK (revenue_usd >= 0),
    FOREIGN KEY (user_id)  REFERENCES dim_users(user_id),
    FOREIGN KEY (track_id) REFERENCES dim_tracks(track_id),
    FOREIGN KEY (date_id)  REFERENCES dim_date(date_id)
);