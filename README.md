# Music Streaming Platform Analytics (2024–2025)

**Author:** Ashutosh Patro  
**Roll Number:** 2500320310036  
**Course:** B.Tech 2nd Year — Data Analytics Project  
**Tools:** Microsoft Power BI Desktop (Star Schema & DAX), Python (`pandas`, `matplotlib`, `seaborn`), SQL, Microsoft Excel  

---

## Project Overview

An end-to-end data analytics project and interactive **2-page Power BI dashboard** built on two years of digital music streaming data (**Jan 2024 – Dec 2025**). Four relational CSV tables (`fact_streams`, `dim_date`, `dim_tracks`, `dim_users`) are modeled in a star schema to track streaming growth, subscription monetization, playback device behavior, regional demand, listener demographics, genre popularity, and top artist performance.

### Headline KPIs (2024–2025)

| Metric | Value |
| :--- | :---: |
| **Total Streams** | **10,000** |
| **Total Revenue (USD)** | **$24.03** |
| **Revenue per 1K Streams** | **$2.40** |
| **Overall Skip Rate** | **30.12%** |
| **Avg Listen Duration** | **132.2 sec** (56.62% avg completion) |
| **Total Listening Hours** | **367.26 hrs** |
| **Active Users** | **500** |
| **YoY Stream Growth (2024 → 2025)** | **+44.14%** (4,096 → 5,904) |

---

## Business Questions Answered

1. How did monthly and quarterly streaming volume and revenue grow across 2024 and 2025?
2. How do **Free** and **Premium** tiers compare on stream share, revenue yield, and skip rates?
3. Which playback devices drive the most traffic and experience the highest skip friction?
4. How do regions, listener age groups, genres, and top artists compare on demand and monetization?
5. What is the direct revenue and engagement impact of skipped streams versus completed plays?

---

## Dataset & Star-Schema Model

All relationships are **One-to-Many (`1:*`)**, single-direction filters from Dimension tables to `fact_streams`, with **0 null values**, **0 duplicate rows**, and **0 unmatched foreign keys**.

| Table | Role | Rows | Primary Key | Relationship |
| :--- | :--- | :---: | :--- | :--- |
| `fact_streams.csv` | Fact | 10,000 | `stream_id` | Central transactional table |
| `dim_date.csv` | Dimension | 731 | `date_id` | `dim_date[date_id]` → `fact_streams[date_id]` (`1:*`) |
| `dim_tracks.csv` | Dimension | 200 | `track_id` | `dim_tracks[track_id]` → `fact_streams[track_id]` (`1:*`) |
| `dim_users.csv` | Dimension | 500 | `user_id` | `dim_users[user_id]` → `fact_streams[user_id]` (`1:*`) |

---

## Core DAX Measures (`_Measures`)

```dax
Total Streams    = COUNTROWS(fact_streams)
Total Revenue    = SUM(fact_streams[revenue_usd])
Skip Rate %      = DIVIDE(SUM(fact_streams[skipped]), [Total Streams], 0)
Avg Listen (Sec) = AVERAGE(fact_streams[listen_duration_sec])
Active Users     = DISTINCTCOUNT(fact_streams[user_id])
```

Calculated column on `dim_date` for continuous 24-month trend plotting:

```dax
Year-Month = FORMAT(dim_date[full_date], "YYYY-MM")
```

---

## Power BI Dashboard Preview

### Page 1 — Executive Overview
KPI cards, 24-month streaming volume trend (`2024-01` to `2025-12`), Subscription Tier revenue share donut chart, and horizontal Device Type bar chart with Year, Region, and Subscription Tier slicers.

![Page 1 - Executive Overview](powerbi/Screenshot%202026-12-23%20140833.png)

### Page 2 — Region & Genre Performance
Region Streams & Revenue combo chart, Genre horizontal bar chart, Age Group column chart, and Top 10 Artists table with conditional data bars paired with Year, Subscription Tier, and Age Group slicers.

![Page 2 - Region and Genre Performance](powerbi/Screenshot%202026-12-23%20140848.png)

---

## Key Analytical Insights

* **Strong YoY Growth:** Streams increased **+44.14%** (4,096 → 5,904) and revenue grew **+42.92%** ($9.89 → $14.14), climbing from **271 streams in Feb 2024** to a peak of **554 streams in Oct 2025**.
* **Premium Drives Monetization:** Premium subscribers generate **76.45% of total revenue ($18.37)** and earn **3.38× more per 1K streams** ($3.75 vs. $1.11 for Free) while skipping **13.42 percentage points less** (23.28% vs. 36.70%).
* **High Cost of Skips:** Skipped plays (3,012 streams) average just **18.3 seconds** and yield **$0.79 / 1K streams**, a **74.5% drop** compared to completed plays (**$3.10 / 1K streams**).
* **Mobile & Genre Hotspots:** **Mobile** captures **56.90% of all plays (5,690)** but has the highest skip rate (**32.44%**). **Pop** leads volume (2,377 streams) with the lowest skip rate (**26.59%**), while **Electronic (35.53%)** and **Hip-Hop (34.35%)** have the highest skip rates.
* **Regional & Youth Concentration:** **North America** leads total demand (3,216 streams; $7.73), while **Europe ($5.93)** out-monetizes **Asia-Pacific ($5.47)** by **+8.4%** despite 56 fewer streams. Listeners aged **18–34** account for **65.19% of total streams (6,519)**, and the **Top 10 artists** drive **52.70% of volume** (led by **Artist_03** with 743 streams).

---

## Repository Structure

```text
music-streaming-analytics/
├── data/                         # Cleaned star-schema CSV tables (dim_date, dim_tracks, dim_users, fact_streams)
├── powerbi/                      # Power BI report (.pbix), Word report (.docx), and dashboard screenshots
│   ├── Power BI Analytics Report.docx
│   ├── Screenshot 2026-12-23 140833.png
│   └── Screenshot 2026-12-23 140848.png
├── report/                       # Full project analytical report
│   └── Final_Project_Report.md
└── README.md
```

---

## Full Documentation

* **Markdown Report:** [Final Project Report](report/Final_Project_Report.md)
* **Word Document:** [Power BI Analytics Report (.docx)](powerbi/Power%20BI%20Analytics%20Report.docx)

---

## How to Explore Locally

1. Clone this repository:
   ```bash
   git clone [https://github.com/ashhutosh-47/Ashutosh-Patro-2500320310036-Music-streaming-analysis.git](https://github.com/ashhutosh-47/Ashutosh-Patro-2500320310036-Music-streaming-analysis.git)
   ```
2. Open the Power BI file in **Microsoft Power BI Desktop** (update CSV source paths under *Transform Data → Data source settings* if prompted).
3. Review the full analysis and tables in `report/Final_Project_Report.md`.
