# Decisions & AI Usage Log (`decisions.md`)

## Q1: Which source did you trust least, and what evidence made you distrust it?
**Answer:** As a standalone primary source, **Our World in Data (`owid_energy_audit.csv`)** is least trustworthy as independent evidence because it republishes Ember's electricity series with a vintage lag (**73.6%–93.6%** exact cell match within `<= 0.01 TWh` across 2010–2024, codebook explicitly citing `Ember 2026`). Among our three ingested core sources, **UNSD (`df_undata_energy`) rows flagged `OBS_STATUS='E'`** (Secretariat estimates) were trusted least on fuel mix—specifically `VNM 2019` (which swung coal vs hydro by `~20 TWh` / `7.73 pp` against both Ember and EIA) and `ZAF 2023` (which reported `6.67 TWh` solar vs `13.9–14.7 TWh` in EIA/Ember due to missing rooftop PV)—so our reconciliation rule downweights UNSD `'E'` observations from `1.0` to `0.5`.

## Q2: How did you establish which sources are independent? Show one place where two sources that looked independent were not.
**Answer:** We combined methodology inspection (`owid_codebook.csv`, Ember methodology documentation, UNSD/EIA definitions) with automated row-level copy detection in `src/build_panel.py`. Two sources look independent by domain and file format yet are **not** independent in practice:
1. **`OWID` vs `Ember`:** Different URLs (`nyc3.digitaloceanspaces.com` vs `ember-energy.org`) and column schemas, yet `277/296` nuclear rows (`93.6%`) and `249/294` gas rows (`84.7%`) match identically to `0.01 TWh`.
2. **`Ember` vs `EIA` in developing countries & USA:** Even across our 3 core sources, Ember pulls EIA verbatim (`<= 0.25 TWh` or `<= 0.4%` across all 7 fuels) in `VEN` (`2010–2022`), `NGA` (`2010–2020`), `COD` (`2010–2020, 2023`), `ETH` (`2010–2022`), `PRY` (`2010–2023`), and uses EIA net for `USA`. Union-find clustering in `src/build_panel.py` prevents double-counting these pairs.

## Q3: Which harmonisation decision was most debatable, and how much does it change the numbers?
**Answer:** **Selective vs blanket net-to-gross scaling on EIA.** Because EIA labels all `INTL.*-12` series *"net generation"*, the textbook step is scaling EIA upward to gross (`~+5%` station own-use). Checking raw data proved a blanket `+5%` rule breaks China (`CHN`): in `2019–2024`, UNSD reports `0` plant own-use (`0927 = 0`) and EIA China already tracks gross NBS output (`10,072.8 vs 10,086.9 TWh` in 2024). Applying a blanket `+5%` factor expands China's 2024 cross-source spread from **`61.87 TWh` to `560.06 TWh`** (`+498 TWh` false error!). Switching to **conditional own-use scaling** (scale only when `UNSD_gross/UNSD_net > 1.015` AND unadjusted EIA sits closer to UNSD net than gross) cuts USA's mean spread from **`233.93 TWh` down to `36.23 TWh`** while keeping China `2024` spread uncorrupted at **`61.87 TWh`**.

## Q4: What could be wrong with your reconciliation rule?
**Answer:** Three limitations remain in the quality-weighted cluster median (`panel.csv`):
1. **Even-cluster ties (`n = 2`):** When only 2 equal-weight clusters exist (`1.0, 1.0`), the weighted median resolves the 50/50 tie to the midpoint of the two independent clusters; if one cluster is systematically biased (e.g., `NGA` where EIA omits `016C` autoproducers and UNSD includes them), a midpoint (`~35.7 TWh`) sits between two incompatible system boundaries rather than picking one definition cleanly.
2. **Fuel-sum non-additivity:** Reconciling each of the 7 fuels independently via cluster median means the sum of 7 reconciled fuels can differ slightly from a reconciled country total when fuel definitions cross boundaries (`MEX` gas vs oil, `JPN` `01MG` coal-gas).
3. **Symmetric single-source band (`±12–15%`):** Single-cluster rows (`106` non-zero rows) use heuristic percentage half-widths rather than fuel-specific variance, which may be slightly wide for stable hydro grids (`PRY`) and tight for crisis grids (`VEN`).

## Q5: Which licence term cost you something you wanted to do?
**Answer:** **Energy Institute Statistical Review of World Energy** (`statistical-review/data-downloads`). Adding EI as a 4th independent historical series would have strengthened fossil/hydro coverage—especially for China (`2010–2024`), India, and OPEC producers—and helped break 2-cluster ties (`MEX`, `JPN`). However, EI gates downloads behind user registration, blocked automated HTTP requests on its terms page (`HTTP 403`), prohibits extensive table reproduction/redistribution without written permission, and embeds third-party S&P Global Platts clauses forbidding redistribution. Because IMDX buyers redistribute and build commercial products on this dataset, we chose **not** to include or bundle EI raw data, preserving clean commercial redistribution rights under CC BY 4.0 (Ember, World Bank), Public Domain (EIA), and UNdata citation terms (`NOTICE`).

---

## AI Usage Log

**Main prompts/tasks delegated to AI assistant:**
- Searching documentation & endpoints for Ember, EIA `INTL.zip`, UNSD `DF_UNDATA_ENERGY` SDMX REST API, OWID, and World Bank Population.
- Drafting exploratory data-profiling scripts, `src/build_panel.py`, `src/make_charts.py`, `tests/test_panel.py`, and Markdown documentation templates.

**3 Specific Times AI Output Was Wrong, Incomplete, or Unsafe (and How It Was Caught & Fixed):**
1. **Deprecated Ember CSV URL returning a 320-byte notice instead of data:**
   - *What happened:* AI initially cited Ember's older `yearly_full_release_long_format.csv` download URL.
   - *How noticed:* Checking HTTP `Content-Length` showed only `320` bytes; reading the downloaded file showed a deprecation pointer instead of generation records.
   - *Fix:* Parsed `https://ember-energy.org/data/yearly-electricity-data/` HTML links and switched `src/config.py` to the live `release_generation_yearly_global.csv` (`16.1 MB`, Dec 2026 release).
2. **UNSD `7000T` thermal mapping double-counted Brazil bagasse (`37 TWh/yr`) and omitted Japan crude oil (`55 TWh`):**
   - *What happened:* AI summed all downloaded `7000T` thermal sub-codes (`01SBF` + `01BS`) and missed `01CR` / `01CP` / `01LBF`.
   - *How noticed:* Wrote an accounting invariant asserting `sum(7000T fuel splits) == 7000 (015C + 016C)` in `audit_discrepancies.py`, which immediately failed by `-36.96 TWh` in Brazil `2024`, `-20.18 TWh` in India `2024`, and `+55.47 TWh` in Japan `2012`.
   - *Fix:* Excluded `01BS` (nested subset under `01SBF`), queried full `7000T` codes for `JPN`/`DEU`/`BRA`, added `01CP`, `01CR`, and `01LBF`, reducing max thermal mismatch across all 300 country-years to `0.00055 TWh`.
3. **Blanket `+5%` EIA net-to-gross harmonisation falsely inflated China by `+498 TWh`:**
   - *What happened:* Initial design assumed every EIA `BKWH` country series needed a uniform `~+5%` gross-up adjustment to match Ember/UNSD gross totals.
   - *How noticed:* Inspecting `CHN 2023–2024` and `IND 2023–2024` raw spreads showed EIA China (`10,072.8 TWh`) was already aligned within `0.14%` of UNSD gross (`10,086.9 TWh`, where `0927=0`), so blanket `+5%` blew `CHN 2024` spread up from `61.87` to `560.06 TWh`.
   - *Fix:* Replaced blanket scaling with conditional UNSD own-use scaling (`ratio > 1.015` and unadjusted EIA strictly closer to UNSD net than gross) and kept the comparison documented in `decisions.md Q3`.
