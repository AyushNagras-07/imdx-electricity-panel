# Data Limits (`LIMITS.md`)

`panel.csv` reconciles public electricity generation across three major databases, but buyers should understand six concrete boundaries where the dataset cannot support high-precision claims:

1. **What `n_independent_sources = 1` means (`266` of `2,100` rows; `106` non-zero):**
   Even when all three datasets publish numbers, `Ember`, `EIA`, and `UNSD` frequently echo a single underlying national release (for example, `PRY`, `COD`, and `ETH` across multiple years, or `VEN` 2010–2011). When copied feeds are collapsed into one cluster, cross-source spread drops to near zero—which creates a false sense of certainty. Any non-zero single-cluster row is flagged (`single_independent_source` or `single_source_2024_provisional`) and assigned an explicit `±12–15%` uncertainty band (`≥ 0.2 TWh`). Single-source cells must never be treated as triple-verified measurements.

2. **Provisional 2024 figures and missing national telemetry:**
   In `2024`, official national questionnaires lag. Ukraine (`UKR`) is completely absent from Ember for `2023–2024` due to wartime grid telemetry blackouts (`partial_coverage_ember_missing`), leaving only EIA and UNSD estimates (`~103–108 TWh`). Across several developing economies, 2024 totals remain subject to retroactive revision.

3. **Fiscal-year leakage in underlying national series:**
   While Ember, EIA, and UNSD publish calendar-year tables, India (CEA), Japan (METI), and Australia report official annual balances on fiscal years (April–March or July–June). Residual `1–3%` shifts between sources reflect different monthly interpolation or calendarization choices rather than physical power changes.

4. **Fuel classification boundary mismatches (`01MG` and thermal splits):**
   Ember groups coal-derived manufactured gases (`01MG`, blast-furnace/coke-oven gas) under `coal`, whereas UNSD (`7000T/01MG`) and EIA place them under `gas`/`other_gas`. This shifts `coal` share permanently by `~4–6 percentage points` in steel-heavy grids like Japan (`JPN`) and Brazil (`BRA`).

5. **Unmeasured off-grid and behind-the-meter generation:**
   Formal statistics capture grid utilities reliably, but informal diesel backup generation in Nigeria (`NGA`) and rapid behind-the-meter rooftop solar in South Africa (`ZAF`) or Viet Nam (`VNM`) are inconsistently estimated (`OBS_STATUS='E'` proxies vs omission).

6. **Generation is not domestic consumption or grid capacity:**
   Bi-national plants create large territorial distortions—most visibly Paraguay (`PRY`, `~7,750 kWh/capita` generated in 2023 via 50% of Itaipu Dam, most of which is exported to Brazil). Do not treat `value_reconciled` as domestic electricity demand.
