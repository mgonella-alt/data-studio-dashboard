-- 2008-only categories by borough. Sexual Offences and Fraud or Forgery appear at LSOA level
-- only in 2008 (later years are 0), so they are removed from 2008 totals for a like-for-like
-- 2008 vs 2016 comparison.
SELECT borough, major_category, SUM(value) AS crimes_2008
FROM `bigquery-public-data.london_crime.crime_by_lsoa`
WHERE year = 2008 AND major_category IN ('Sexual Offences', 'Fraud or Forgery')
GROUP BY borough, major_category
HAVING crimes_2008 > 0
ORDER BY borough, major_category;
