-- Category mix by borough, 2016 (counts per major category)
-- Techniques: filter, PIVOT
SELECT * FROM (
  SELECT borough, major_category, value
  FROM `bigquery-public-data.london_crime.crime_by_lsoa`
  WHERE year = 2016
)
PIVOT (SUM(value) FOR major_category IN (
  'Theft and Handling' AS theft_handling, 'Violence Against the Person' AS violence,
  'Burglary' AS burglary, 'Criminal Damage' AS criminal_damage, 'Robbery' AS robbery,
  'Drugs' AS drugs, 'Other Notifiable Offences' AS other_notifiable,
  'Sexual Offences' AS sexual_offences, 'Fraud or Forgery' AS fraud_forgery))
ORDER BY borough;
