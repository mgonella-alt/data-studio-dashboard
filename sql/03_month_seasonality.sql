-- Monthly crime totals (London), one row per year, one column per month
-- Techniques: CTE, PIVOT
WITH m AS (
  SELECT year, month, SUM(value) AS crimes
  FROM `bigquery-public-data.london_crime.crime_by_lsoa`
  GROUP BY year, month
)
SELECT * FROM m
PIVOT (SUM(crimes) FOR month IN (1 AS m01, 2 AS m02, 3 AS m03, 4 AS m04, 5 AS m05, 6 AS m06,
                                 7 AS m07, 8 AS m08, 9 AS m09, 10 AS m10, 11 AS m11, 12 AS m12))
ORDER BY year;
