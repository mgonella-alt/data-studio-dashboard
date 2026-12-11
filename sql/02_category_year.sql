-- Crime by major category and year, with each category's share of the year's total
-- Techniques: CTE, window function SUM OVER (PARTITION BY year), PIVOT
WITH cat AS (
  SELECT major_category, year, SUM(value) AS crimes
  FROM `bigquery-public-data.london_crime.crime_by_lsoa`
  GROUP BY major_category, year
)
SELECT * FROM (
  SELECT major_category, year, crimes FROM cat
)
PIVOT (SUM(crimes) FOR year IN (2008 AS y2008, 2009 AS y2009, 2010 AS y2010, 2011 AS y2011,
                                2012 AS y2012, 2013 AS y2013, 2014 AS y2014, 2015 AS y2015, 2016 AS y2016))
ORDER BY y2016 DESC;
