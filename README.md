# London Crime 2008–2016: BigQuery + Data Studio

*Public sector · BigQuery SQL*

Nine years of Metropolitan Police recorded crime for London's 32 boroughs and 4,835 neighbourhoods (LSOAs), aggregated in BigQuery: which crimes rose, which fell, where and when.

**[Open the interactive dashboard](https://mgonella-alt.github.io/data-studio-dashboard/)** · **[Data Studio report](https://datastudio.google.com/reporting/e47526f9-dc82-4a0c-a38f-0595080b198b/page/TlJ0C)** · [Findings deck (PDF)](deck/data-studio-dashboard-findings.pdf) · [PowerPoint](deck/data-studio-dashboard-findings.pptx)

![Dashboard screenshot](images/dashboard.png)

## At a glance

| Recorded crimes, 2016 | Rebound since 2014 | Violence against the person | Crime in the busiest 10% of areas |
|---|---|---|---|
| **736,121** | **+8.2%** | **+45%** | **34.5%** |

## Key findings

- London's recorded crime was almost flat over the period (+0.6% like-for-like, 732,043 in 2008 vs 736,121 in 2016), but not steady: it fell to a low of 680,183 in 2014 and then rose 8.2% in two years.
- The mix changed sharply. Violence against the person rose 45% (to 232,381), driven by harassment (+81%), common assault (+72%) and wounding/GBH (+170%). Recorded violence is sensitive to recording practice, so part of this rise may reflect better recording rather than more incidents.
- Offences against property and drug possession fell: possession of drugs -45%, theft from motor vehicles -33%, burglary in a dwelling -24%, and criminal damage as a whole -30%.
- Boroughs moved in different directions: Hackney (+30%) and Tower Hamlets (+25%) rose most, while Sutton (-17%) fell most. Westminster stays top with 6.6% of London's recorded crime, 57% of it theft and handling.
- Crime is concentrated in a few places: the busiest 10% of LSOAs account for 34.5% of recorded crime in 2016 (up from 32.9% in 2008) and the busiest 1% for about 10%. Per day, November is the busiest month and December the quietest (2,036 vs 1,852 crimes a day).

## Data & method

- Aggregated in BigQuery (13.5m LSOA-month rows) with 7 SQL queries in sql/: CTEs, PIVOT, window functions (RANK, ROW_NUMBER, SUM/COUNT OVER) and SAFE_DIVIDE. About 4 GB scanned in total; each query was dry-run first.
- Like-for-like: Sexual Offences and Fraud or Forgery appear at LSOA level only in 2008 (6,598 records), so they are excluded from all trend comparisons and from 2008 borough totals.
- City of London is left out of borough comparisons: it has its own police force and only a handful of LSOA-level records (none in 2008–2010).
- Seasonality uses crimes per day for each month (adjusting for month length and leap years). Figures are police-recorded crime, not total crime; recording practice changed during the period.

**Source:** Metropolitan Police Service recorded crime by LSOA, via London Datastore; BigQuery public dataset bigquery-public-data.london_crime.crime_by_lsoa (Open Government Licence; queried 11 Dec 2026)

## BigQuery SQL

All aggregation runs in BigQuery against the public table `bigquery-public-data.london_crime.crime_by_lsoa` (13.5 million LSOA-month rows, 2008–2016), billed to a personal Google Cloud project. Each query was dry-run first; each scans 0.3–0.8 GB. Results are small CSVs in `data/` (one per query, same number).

| Query | What it answers | Techniques |
|---|---|---|
| [`01_borough_year.sql`](sql/01_borough_year.sql) | Crimes by borough and year, change since 2008, rank, share of London | CTE, `PIVOT`, `RANK() OVER`, `SUM() OVER ()`, `SAFE_DIVIDE` |
| [`02_category_year.sql`](sql/02_category_year.sql) | Major category trends | CTE, `PIVOT` |
| [`03_month_seasonality.sql`](sql/03_month_seasonality.sql) | Monthly totals for seasonality | CTE, `PIVOT` on month |
| [`04_borough_category_mix.sql`](sql/04_borough_category_mix.sql) | Crime mix by borough, 2016 | `PIVOT` on category |
| [`05_minor_category_change.sql`](sql/05_minor_category_change.sql) | Which offence types rose or fell most, 2008 vs 2016 | Conditional aggregation, `RANK() OVER` |
| [`06_lsoa_concentration.sql`](sql/06_lsoa_concentration.sql) | Share of crime in the busiest 10% / 1% of neighbourhoods | `ROW_NUMBER()` / `COUNT() OVER (PARTITION BY year)`, `APPROX_QUANTILES` |
| [`07_borough_2008_not_comparable.sql`](sql/07_borough_2008_not_comparable.sql) | 2008-only categories, removed for like-for-like comparisons | Filter, `HAVING` |

`analysis/p_crime.py` checks that the separate query outputs reconcile (borough, category and monthly totals all sum to the same yearly London totals) before building the dashboard.

**Data quality found along the way:** Sexual Offences and Fraud or Forgery exist at LSOA level only for 2008, so a naive 2008 vs 2016 comparison understates the change; and the City of London has no LSOA-level records for 2008–2010 (query 01 needed `SAFE_DIVIDE` to avoid a division-by-zero error).

## Data Studio report

**[Open the Google Data Studio report](https://datastudio.google.com/reporting/e47526f9-dc82-4a0c-a38f-0595080b198b/page/TlJ0C)**

The same BigQuery aggregate (`data/datastudio_borough_year_long.csv`: 32 boroughs × 9 years, like-for-like) loaded into a Google Sheet and built into a Data Studio report: a total scorecard, the yearly trend, all 32 boroughs ranked, and a borough drop-down that filters every chart.

![Data Studio report](images/datastudio_report.png)

## Borough view

Pick any of the 32 boroughs in the filter to compare it with London: trend indexed to 2008, crime mix, year-on-year change and where it sits among all boroughs.

![Borough view: Hackney](images/borough_view_hackney.png)

## Dashboard features

- KPI cards, 6 charts and a **borough filter** that recomputes everything
- Hover tooltips, a table view for every chart, light/dark mode
- Colour-blind-safe palette, no dual axes, values formatted for reading

## Repository contents

```
index.html                 interactive dashboard (self-contained, Chart.js)
sql/                       the 7 BigQuery SQL queries
data/                      query results (CSV, one per query)
analysis/                  Python: checks, metrics and dashboard build
deck/                      findings deck (.pptx and .pdf)
images/                    screenshots (light, dark, borough view)
```

## Reproduce

```bash
pip install -r analysis/requirements.txt
python analysis/build.py      # rebuilds index.html from data/
```

To rerun the SQL, paste any file from `sql/` into the BigQuery console (the dataset is public; you need your own Google Cloud project for billing, and the free tier covers it).


## Tools

Google BigQuery (SQL) · Google Data Studio · Python (pandas, NumPy) · Chart.js · PowerPoint (native, editable charts) · GitHub Pages

---
Michael Gonella · Data Analytics Portfolio
