-- @name: q1_monthly_trend_mom_lag
-- BQ1: Monthly streams, active users, and Month-over-Month growth using LAG()
WITH monthly AS (
    SELECT
        d.year,
        d.month,
        printf('%04d-%02d', d.year, d.month) AS year_month,
        COUNT(f.stream_id) AS total_streams,
        COUNT(DISTINCT f.user_id) AS active_users,
        ROUND(SUM(f.revenue_usd), 2) AS total_revenue
    FROM fact_streams f
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY d.year, d.month
)
SELECT
    year_month,
    total_streams,
    active_users,
    total_revenue,
    LAG(total_streams) OVER (ORDER BY year, month) AS prev_month_streams,
    ROUND(
        100.0 * (total_streams - LAG(total_streams) OVER (ORDER BY year, month))
        / NULLIF(LAG(total_streams) OVER (ORDER BY year, month), 0),
        2
    ) AS mom_growth_pct
FROM monthly
ORDER BY year, month;

-- @name: q2_genre_performance
-- BQ2: Total streams, avg listen duration, completion %, and skip % by genre
SELECT
    t.genre,
    COUNT(f.stream_id) AS total_streams,
    ROUND(AVG(f.listen_duration_sec), 1) AS avg_listen_sec,
    ROUND(100.0 * AVG(f.listen_duration_sec / t.duration_sec), 2) AS avg_completion_pct,
    ROUND(100.0 * AVG(f.skipped), 2) AS skip_rate_pct,
    ROUND(SUM(f.revenue_usd), 2) AS total_revenue
FROM fact_streams f
JOIN dim_tracks t ON f.track_id = t.track_id
GROUP BY t.genre
ORDER BY total_streams DESC;

-- @name: q3_region_tier_revenue
-- BQ3: Streaming volume and revenue breakdown by region & subscription tier
SELECT
    u.region,
    u.subscription_tier,
    COUNT(f.stream_id) AS total_streams,
    COUNT(DISTINCT f.user_id) AS active_users,
    ROUND(SUM(f.revenue_usd), 2) AS total_revenue,
    ROUND(SUM(f.revenue_usd) / COUNT(DISTINCT f.user_id), 4) AS rev_per_user
FROM fact_streams f
JOIN dim_users u ON f.user_id = u.user_id
GROUP BY u.region, u.subscription_tier
ORDER BY u.region, total_revenue DESC;

-- @name: q4_problem_area_skip_rate
-- BQ4: High-risk skip rate segments by subscription tier, device, and genre
SELECT
    u.subscription_tier,
    f.device_type,
    t.genre,
    COUNT(f.stream_id) AS total_streams,
    ROUND(100.0 * AVG(f.skipped), 2) AS skip_rate_pct
FROM fact_streams f
JOIN dim_users u ON f.user_id = u.user_id
JOIN dim_tracks t ON f.track_id = t.track_id
GROUP BY u.subscription_tier, f.device_type, t.genre
HAVING COUNT(f.stream_id) >= 30
ORDER BY skip_rate_pct DESC
LIMIT 15;

-- @name: q5_top_10_artists
-- BQ5: Top 10 artists by streams, revenue, and share of total platform streams
SELECT
    t.artist_name,
    COUNT(f.stream_id) AS total_streams,
    ROUND(100.0 * COUNT(f.stream_id) / (SELECT COUNT(*) FROM fact_streams), 2) AS stream_share_pct,
    ROUND(SUM(f.revenue_usd), 2) AS total_revenue,
    ROUND(100.0 * AVG(f.skipped), 2) AS skip_rate_pct
FROM fact_streams f
JOIN dim_tracks t ON f.track_id = t.track_id
GROUP BY t.artist_name
ORDER BY total_streams DESC
LIMIT 10;

-- @name: q6_listen_engagement_buckets
-- Engagement segmentation using CASE expression
SELECT
    CASE
        WHEN f.skipped = 1 THEN '1. Skipped (<30s)'
        WHEN (f.listen_duration_sec / t.duration_sec) < 0.75 THEN '2. Partial (30s-75%)'
        ELSE '3. Full Listen (>=75%)'
    END AS engagement_bucket,
    COUNT(f.stream_id) AS total_streams,
    ROUND(100.0 * COUNT(f.stream_id) / (SELECT COUNT(*) FROM fact_streams), 2) AS pct_of_streams,
    ROUND(SUM(f.revenue_usd), 2) AS total_revenue
FROM fact_streams f
JOIN dim_tracks t ON f.track_id = t.track_id
GROUP BY engagement_bucket
ORDER BY engagement_bucket;

-- @name: q7_weekend_vs_weekday
-- Listening behavior comparison: Weekday vs Weekend
SELECT
    CASE WHEN d.is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(f.stream_id) AS total_streams,
    COUNT(DISTINCT d.date_id) AS total_days,
    ROUND(1.0 * COUNT(f.stream_id) / COUNT(DISTINCT d.date_id), 1) AS avg_streams_per_day,
    ROUND(100.0 * AVG(f.skipped), 2) AS skip_rate_pct
FROM fact_streams f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY day_type;