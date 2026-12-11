-- Minor categories: 2008 vs 2016, change and rank of change
-- Techniques: conditional aggregation, CTE, window function RANK
WITH t AS (
  SELECT major_category, minor_category,
    SUM(IF(year = 2008, value, 0)) AS crimes_2008,
    SUM(IF(year = 2016, value, 0)) AS crimes_2016
  FROM `bigquery-public-data.london_crime.crime_by_lsoa`
  WHERE year IN (2008, 2016)
  GROUP BY major_category, minor_category
)
SELECT major_category, minor_category, crimes_2008, crimes_2016,
  crimes_2016 - crimes_2008 AS change,
  ROUND(SAFE_DIVIDE(crimes_2016 - crimes_2008, crimes_2008) * 100, 1) AS change_pct,
  RANK() OVER (ORDER BY crimes_2016 - crimes_2008 DESC) AS rank_increase
FROM t
ORDER BY change DESC;
