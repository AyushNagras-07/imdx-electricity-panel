-- name: duplicate_keys
SELECT country_iso3, year, source_type, COUNT(*) AS cnt
FROM panel
GROUP BY country_iso3, year, source_type
HAVING COUNT(*) > 1;

-- name: bound_violations
SELECT country_iso3, year, source_type, value_reconciled, uncertainty_low, uncertainty_high
FROM panel
WHERE uncertainty_low < 0
   OR uncertainty_low > value_reconciled + 1e-6
   OR value_reconciled > uncertainty_high + 1e-6;

-- name: single_source_narrow_bands
SELECT country_iso3, year, source_type, value_reconciled, uncertainty_low, uncertainty_high
FROM panel
WHERE n_independent_sources = 1
  AND value_reconciled > 0
  AND ((uncertainty_high - uncertainty_low) / value_reconciled) < 0.239;

-- name: q7a_top5_sql
WITH annual AS (
    SELECT
        country_iso3,
        year,
        SUM(value_reconciled) AS total_twh,
        SUM(CASE WHEN source_type IN ('solar', 'wind') THEN value_reconciled ELSE 0.0 END) AS sw_twh
    FROM panel
    WHERE year IN (2015, 2023)
    GROUP BY country_iso3, year
),
shares AS (
    SELECT
        country_iso3,
        MAX(CASE WHEN year = 2015 THEN 100.0 * sw_twh / total_twh END) AS share_2015,
        MAX(CASE WHEN year = 2023 THEN 100.0 * sw_twh / total_twh END) AS share_2023
    FROM annual
    GROUP BY country_iso3
)
SELECT
    country_iso3,
    ROUND(share_2023 - share_2015, 2) AS pp_change
FROM shares
ORDER BY pp_change DESC
LIMIT 5;
