-- How concentrated is crime? Share of each year's crime in the top 10% and top 1% of LSOAs
-- Techniques: CTE, window functions NTILE / ROW_NUMBER / COUNT OVER, conditional aggregation
WITH l AS (
  SELECT year, lsoa_code, SUM(value) AS crimes
  FROM `bigquery-public-data.london_crime.crime_by_lsoa`
  GROUP BY year, lsoa_code
),
ranked AS (
  SELECT year, crimes,
    ROW_NUMBER() OVER (PARTITION BY year ORDER BY crimes DESC) AS rn,
    COUNT(*)    OVER (PARTITION BY year) AS n_lsoa
  FROM l
)
SELECT year, ANY_VALUE(n_lsoa) AS lsoas, SUM(crimes) AS total,
  ROUND(SUM(IF(rn <= n_lsoa * 0.10, crimes, 0)) / SUM(crimes) * 100, 2) AS top10pct_share,
  ROUND(SUM(IF(rn <= n_lsoa * 0.01, crimes, 0)) / SUM(crimes) * 100, 2) AS top1pct_share,
  APPROX_QUANTILES(crimes, 2)[OFFSET(1)] AS median_lsoa_crimes
FROM ranked
GROUP BY year
ORDER BY year;
