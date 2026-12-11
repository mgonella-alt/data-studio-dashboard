-- London recorded crime by borough and year, 2008-2016
-- Source: bigquery-public-data.london_crime.crime_by_lsoa (Metropolitan Police Service via London Datastore)
-- Techniques: CTE, PIVOT, window functions (RANK, SUM OVER), SAFE_DIVIDE
-- (City of London has years with zero LSOA-level records, hence SAFE_DIVIDE)
WITH by_year AS (
  SELECT borough, year, SUM(value) AS crimes
  FROM `bigquery-public-data.london_crime.crime_by_lsoa`
  GROUP BY borough, year
),
wide AS (
  SELECT * FROM by_year
  PIVOT (SUM(crimes) FOR year IN (2008 AS y2008, 2009 AS y2009, 2010 AS y2010, 2011 AS y2011,
                                  2012 AS y2012, 2013 AS y2013, 2014 AS y2014, 2015 AS y2015, 2016 AS y2016))
)
SELECT borough, y2008, y2009, y2010, y2011, y2012, y2013, y2014, y2015, y2016,
  ROUND(SAFE_DIVIDE(y2016 - y2008, y2008) * 100, 2) AS change_2008_2016_pct,
  ROUND(SAFE_DIVIDE(y2016 - y2015, y2015) * 100, 2) AS yoy_2016_pct,
  RANK() OVER (ORDER BY y2008 DESC)                  AS rank_2008,
  RANK() OVER (ORDER BY y2016 DESC)                  AS rank_2016,
  ROUND(y2016 / SUM(y2016) OVER () * 100, 2)         AS share_of_london_2016_pct
FROM wide
ORDER BY y2016 DESC;
