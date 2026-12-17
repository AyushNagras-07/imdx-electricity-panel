# Dataset Card: IMDX Reconciled Electricity Generation Panel (2010–2024)

## Summary
`panel.csv` is a licence-clean, source-audited country-year-fuel electricity generation dataset covering **20 countries** across all World Bank income levels from **2010 to 2024** (`2,100` rows, `7` canonical generation sources, `TWh`, gross generation basis). Rather than averaging conflicting public spreadsheets blindly, it isolates independent evidence clusters, adjusts verifiable net-vs-gross definitional gaps, flags Secretariat estimates and missing series, and attaches empirical uncertainty bounds to every row.

## Intended Use (For IMDX Buyers)
- Cross-country power-mix benchmarking where clear provenance, licence safety, and cross-source uncertainty intervals matter.
- Renewable transition tracking (`solar`, `wind`, `hydro`, `nuclear`) with explicit sensitivity notes where source choice alters rankings.
- Out-of-scope uses are documented in [LIMITS.md](LIMITS.md).

## Schema (`panel.csv`)
| Column | Type | Description |
| :--- | :--- | :--- |
| `country_iso3` | string | ISO 3166-1 alpha-3 country code (`20` countries) |
| `country_name` | string | Standardized English country name |
| `income_group` | string | World Bank income classification (`High`, `Upper-middle`, `Lower-middle`, `Low`, `Unclassified`) |
| `year` | integer | Calendar year (`2010`–`2024`) |
| `source_type` | string | One of `coal`, `gas`, `hydro`, `nuclear`, `wind`, `solar`, `other` |
| `value_reconciled` | float | Quality-weighted cluster median in `TWh` (gross generation basis) |
| `uncertainty_low` | float | Lower bound (`TWh`, `>= 0.0`); widened `±12–15%` when `n_independent_sources == 1` |
| `uncertainty_high` | float | Upper bound (`TWh`); matches max independent cluster value or widened single-source upper band |
| `n_independent_sources` | integer | Number of distinct independent source clusters (`1`, `2`, or `3`) |
| `method` | string | `quality_weighted_cluster_median` or `single_cluster_median(<source>)` |
| `flag` | string | Quality/coverage status (`reconciled_multi_source`, `high_disagreement`, `includes_unsd_estimate`, `partial_coverage_ember_missing`, `single_independent_source`, `single_source_2024_provisional`, `single_source_structural_zero`) |

## What Users May and May Not Do
- **May do (Commercial & Analytical Reuse):** Resell, redistribute, embed in BI tools, or build commercial analytics on `panel.csv` and `outputs/*` under **CC BY 4.0** (Ember, World Bank), **Public Domain** (U.S. EIA), and **UNdata Free Reuse with Citation** (UNSD), provided attributions in [NOTICE](NOTICE) are preserved.
- **Must do:** Preserve source attribution from [NOTICE](NOTICE), preserve `uncertainty_low`/`uncertainty_high`/`flag` when surfacing noisy countries (`VEN`, `MEX`, `NGA`, `VNM`), and respect single-source flags.
- **Must NOT do:** Claim `n_independent_sources = 3` guarantees three completely independent ground surveys (national ministries often feed multiple compilers), redistribute excluded third-party **Energy Institute** files as part of this bundle, or imply endorsement by Ember, EIA, UNSD, or the World Bank.

## Reproducibility & Companion QA Artifacts
Run `make run` from a clean clone to re-verify SHA-256 checksums (`data/raw/manifest.json`), rebuild `panel.csv`, generate companion QA tables (`outputs/reconciliation_diagnostics.csv`, `outputs/yoy_shocks.csv`, `outputs/discrepancy_ranked.csv`), execute SQL checks (`sql/checks.sql`), regenerate charts, and run `tests/test_panel.py`.
