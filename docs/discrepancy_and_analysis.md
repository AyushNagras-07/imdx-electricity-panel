# Discrepancy Analysis, Planning Questions & Sanity Check (`docs/discrepancy_and_analysis.md`)

## 1. Top 10 Worst Country-Year Discrepancies (Post-Harmonisation)

Discrepancy is measured after conditional gross/net harmonisation as fuel-level L1 spread (`sum across 7 fuels of max(source) - min(source)`) divided by mean total generation (`outputs/discrepancy_ranked.csv`). Before harmonisation, the largest absolute spread was `USA` (`233.9 TWh` average gap due to Ember/EIA Net vs UNSD Gross), which drops to `36.2 TWh` after conditional own-use scaling.

| Rank | Country | Year | Ember (TWh) | EIA Harm. (TWh) | UNSD (TWh) | Total Spread (%) | Fuel L1 (TWh) | Fuel L1 (%) | Largest Single-Fuel Gap | UNSD Status |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | `VEN` Venezuela | 2019 | 85.14 | 85.14 | 79.76 | 6.45% | 31.87 | **38.23%** | `hydro` (13.15 TWh) | `A` |
| 2 | `MEX` Mexico | 2020 | 353.23 | 332.18 | 331.49 | 6.41% | 110.86 | **32.70%** | `gas` (61.84 TWh) | `A` |
| 3 | `VEN` Venezuela | 2023 | 71.96 | 71.90 | 82.80 | 14.43% | 18.86 | **24.97%** | `gas` (14.70 TWh) | `A` |
| 4 | `MEX` Mexico | 2021 | 358.01 | 375.31 | 350.36 | 6.91% | 89.25 | **24.71%** | `gas` (42.81 TWh) | `A` |
| 5 | `VEN` Venezuela | 2024 | 80.13 | 83.99 | 94.04 | 16.16% | 20.77 | **24.14%** | `gas` (15.03 TWh) | `A` |
| 6 | `VEN` Venezuela | 2018 | 99.70 | 99.71 | 94.34 | 5.49% | 19.82 | **20.24%** | `hydro` (7.13 TWh) | `A` |
| 7 | `MEX` Mexico | 2024 | 388.06 | 379.33 | 385.05 | 2.27% | 76.62 | **19.95%** | `gas` (36.88 TWh) | `A` |
| 8 | `VNM` Viet Nam | 2019 | 236.89 | 236.96 | 232.60 | 1.85% | 45.73 | **19.42%** | `coal` (20.16 TWh) | `E` |
| 9 | `MEX` Mexico | 2019 | 349.08 | 331.32 | 340.04 | 5.22% | 64.89 | **19.08%** | `gas` (35.21 TWh) | `A` |
| 10 | `MEX` Mexico | 2022 | 367.98 | 334.94 | 364.71 | 9.28% | 66.20 | **18.60%** | `gas` (35.22 TWh) | `A` |

*(Note: By total generation spread alone, Nigeria `NGA` 2014 leads all country-years at `16.96%` [`32.28` Ember / `33.23` EIA harm. vs `38.14` UNSD], driven by UNSD's inclusion of industrial autoproducers `016C`.)*

---

## 2. Primary Root Causes for 3 Key Discrepancies

### Case 1: Mexico (`MEX` 2020–2024 — Rank #2, #4, #7, #9, #10; `110.9 TWh` gap in 2020)
- **What disagreed:** Total generation stays fairly close (`331.5` UNSD vs `332.2` EIA harm. vs `353.2` Ember in 2020), yet `gas` vs `other` (fuel oil) diverges by **~62 TWh**: Ember reports `241.88 TWh` gas and `23.62 TWh` other, whereas UNSD reports `179.81 TWh` natural gas (`01NG`), `37.66 TWh` fuel oil (`01RF`), `5.13 TWh` petroleum products (`01PP`), and `3.28 TWh` diesel (`01DL`)—giving `60.19 TWh` `other`.
- **Root cause:** Divergent reporting boundaries between state utility **CFE** (which emphasizes its fuel-oil steam fleet and state hydro) and **SENER / CENACE** national balances (which include private Independent Power Producers and **PEMEX** cogeneration). In addition, Ember applies thermal disaggregation weights to monthly gas/thermal updates that reallocate PEMEX/CFE dual-fuel heavy fuel oil (`combustóleo`) into gas, widened further during the 2021 Texas freeze fuel-switching event.
- **Primary citations:** Ember Yearly Electricity Methodology ([ember-energy.org](https://ember-energy.org/data/yearly-electricity-data/)), UNSD IRES Autoproducer & Transformation Definitions ([unstats.un.org](https://unstats.un.org)), and CFE / SENER national balance scope notes ([cfe.gob.mx](https://www.cfe.gob.mx)).

### Case 2: Viet Nam (`VNM` 2019 — Rank #8; `45.73 TWh` fuel gap, `7.73 pp` coal-share gap)
- **What disagreed:** Total generation agrees within `1.85%` (`232.6–237.0 TWh`), but **UNSD** reports `100.00 TWh` coal (`42.99%` share) and `85.10 TWh` hydro, whereas **Ember** and **EIA** report `118.8–120.2 TWh` coal (`50.1–50.7%` share) and `66.12 TWh` hydro (`~19–20 TWh` swing between coal and hydro).
- **Root cause:** Inspection of UNSD `OBS_STATUS` reveals **`OBS_STATUS = 'E'` (UNSD Secretariat Estimate)** specifically for `VNM 2019`. While Ember and EIA reflect EVN/national thermal dispatch showing surging coal output and dry-year hydro curtailment, the UNSD provisional Secretariat estimate over-allocated output to hydro.
- **Primary citations:** UNSD `DF_UNDATA_ENERGY` observation status metadata (`OBS_STATUS='E'` verified in `data/raw/unsd_energy.csv`) and UNSD Energy Statistics Database methodology ([data.un.org](https://data.un.org)).

### Case 3: Nigeria (`NGA` 2013–2016 — Worst total spread `16.4–17.0%`) & Venezuela (`VEN` 2019/2023–2024 — Rank #1, #3, #5)
- **Nigeria (`NGA`):** Ember and EIA match verbatim at `32.28 TWh` in 2014 (`26.88–26.89` gas, `5.35` hydro), while UNSD reports `38.14 TWh` (`32.78` gas). UNSD separates `015C` main-activity grid thermal (`11.26 TWh` in 2021) from **`016C` captive autoproducers (`21.48 TWh` in 2021)**, reflecting Nigeria's huge industrial/commercial self-generation captured under NERC captive permits (~7,700+ MW) that EIA/Ember's grid-focused series omit.
- **Venezuela (`VEN`):** Following institutional collapse after 2016, Ember copied EIA (`85.14 == 85.14` in 2019), while UNSD estimated higher Guri hydro (`62.79 vs 49.64 TWh`) and lower fossil thermal (`16.8 vs 35.4 TWh`), yielding a `38.2%` fuel-mix divergence despite similar totals.
- **Primary citations:** NERC Captive Power Permit & grid generation reports ([nerc.gov.ng](https://nerc.gov.ng)), UNSD IRES Autoproducer standard ([unstats.un.org](https://unstats.un.org)), and EIA International Energy Statistics methodology ([eia.gov](https://www.eia.gov)).

---

## 3. Answers to Three Planning Questions (With Uncertainty)

See visual summary in `outputs/fig_discrepancy_and_q7.png` and full breakdown in `outputs/q7_answers.json`.

### (a) Which 5 countries grew solar + wind share fastest (2015–2023), and is it robust to source choice?
- **Reconciled Top 5 (`2015 -> 2023` share gain, with conservative uncertainty interval `[min_23 - max_15, max_23 - min_15]`):**
  1. **Australia (`AUS`):** **`+21.41 pp`** (`[+19.09, +21.87] pp`)
  2. **Germany (`DEU`):** **`+21.15 pp`** (`[+19.94, +22.24] pp`)
  3. **United Kingdom (`GBR`):** **`+19.04 pp`** (`[+18.57, +19.76] pp`)
  4. **Brazil (`BRA`):** **`+17.05 pp`** (`[+16.78, +17.05] pp`)
  5. **Poland (`POL`):** **`+14.65 pp`** (`[+14.32, +14.65] pp`) — narrowly ahead of **Viet Nam (`VNM`)** at **`+14.21 pp`** (`[+13.83, +15.76] pp`).
- **Robustness check:** The **Top 4 membership (`DEU, AUS, GBR, BRA`) is 100% robust** across all three sources, although `#1/#2` swap (`DEU` leads in Ember `+21.77` and UNSD `+21.00`; `AUS` leads in EIA `+21.91` and reconciled `+21.41`). **Rank #5 flips depending on source:** Ember ranks **`VNM` #5 (`+15.06 pp` vs `POL +14.67 pp`)**, whereas EIA (`POL +14.57` vs `VNM +13.95`) and UNSD (`POL +14.47` vs `VNM +14.00`) both put **`POL` #5**.

### (b) Whose coal share is least reliable across sources, and why?
- **Worst sustained multi-year unreliability — Japan (`JPN`):** Mean cross-source spread of **`4.23 pp`** across `2010–2024` (peaking at **`6.23 pp`** in 2023: Ember `32.47%` vs EIA harm. `27.31%` vs UNSD `26.25%`). Why: Ember includes **`~20.9–24.8 TWh/yr` of coal-derived manufactured gases (`01MG`: blast-furnace & coke-oven gas)** inside `Coal`, whereas UNSD (`7000T/01MG`) and EIA classify them under `Gas` / `Other gases`, plus residual nuclear-restart gross/net differences.
- **Worst single-year coal shock — Viet Nam (`VNM`, 2019):** **`7.73 pp`** spread (`Ember 50.72%`, `EIA 50.14%` vs `UNSD 42.99%`) caused by UNSD's `OBS_STATUS='E'` Secretariat estimate shifting `~19–20 TWh` from coal to hydro.
- Next least reliable: **South Africa (`ZAF`)** (`mean 2.01 pp`, `max 3.84 pp` in 2024) and **Mexico (`MEX`)** (`mean 1.80 pp`, `max 4.81 pp` in 2023).

### (c) Own question where the answer flips depending on the source: *"In 2023, did South Africa (`ZAF`) generate more electricity from solar or wind?"*
- **Under Ember:** **Solar wins** (`14.74 TWh` solar vs `11.60 TWh` wind, `+3.14 TWh`).
- **Under EIA (harm.):** **Solar wins** (`13.91 TWh` solar vs `9.72 TWh` wind, `+4.19 TWh`).
- **Under UNSD (`OBS_STATUS='E'`):** **Wind wins** (`9.72 TWh` wind vs `6.67 TWh` solar, `-3.05 TWh` flip!).
- **Why it flips:** During South Africa's 2022–2023 load-shedding crisis, private households and businesses rapidly installed unmetered behind-the-meter rooftop PV. Ember tracks this via Eskom/import proxies (`14.74 TWh`), whereas UNSD's `2023` estimated feed captured grid wind (`9.72 TWh`) but missed more than half of private solar (`6.67 TWh`). Reconciled result: `13.91 TWh` solar (`[6.67, 14.74]`) vs `9.72 TWh` wind (`[9.53, 11.60]`).

---

## 4. Bonus Sanity Check: Electricity Per Capita (`World Bank SP.POP.TOTL`)

Joining `panel.csv` annual totals with World Bank total population (`outputs/bonus_per_capita_check.csv`) confirms two things:
1. **Zero unit/magnitude errors (`1000x` GWh bugs ruled out):** High-income grids sit cleanly in `4,278–13,187 kWh/person`, middle-income grids in `1,353–6,665`, and low-access grids at the bottom (`126–182`).
2. **Real structural outlier caught — Paraguay (`PRY` = `7,750 kWh/person` in 2023):** Higher generation per capita than Germany (`6,244`), China (`6,665`), or Brazil (`3,332`), despite upper-middle-income status. That confirms why generation statistics cannot proxy domestic electricity consumption: 50% of **Itaipu Binacional's** hydro output is allocated to Paraguay (`6.84M` people) even though most of that power is exported to Brazil.

| ISO3 | Country | Income Group | 2023 Total (TWh) | Population (2023) | kWh / Capita |
| :--- | :--- | :--- | ---: | ---: | ---: |
| `USA` | United States | High | 4,440.78 | 336,755,052 | 13,187.0 |
| `AUS` | Australia | High | 274.83 | 26,659,922 | 10,308.6 |
| `JPN` | Japan | High | 1,000.06 | 124,516,650 | 8,031.6 |
| `PRY` | Paraguay *(Itaipu distortion)* | Upper-middle | 53.04 | 6,844,146 | 7,750.0 |
| `CHN` | China | Upper-middle | 9,402.74 | 1,410,710,000 | 6,665.3 |
| `DEU` | Germany | High | 520.03 | 83,287,273 | 6,243.8 |
| `POL` | Poland | High | 164.92 | 36,687,353 | 4,495.2 |
| `GBR` | United Kingdom | High | 293.14 | 68,526,000 | 4,277.7 |
| `TUR` | Turkiye | Upper-middle | 325.84 | 85,325,965 | 3,818.7 |
| `ZAF` | South Africa | Upper-middle | 227.08 | 63,212,384 | 3,592.3 |
| `BRA` | Brazil | Upper-middle | 703.56 | 211,140,729 | 3,332.2 |
| `MEX` | Mexico | Upper-middle | 377.88 | 129,739,759 | 2,912.6 |
| `UKR` | Ukraine | Lower-middle | 107.08 | 37,732,836 | 2,837.8 |
| `VNM` | Viet Nam | Lower-middle | 271.59 | 100,352,192 | 2,706.3 |
| `VEN` | Venezuela | Unclassified | 71.78 | 28,300,854 | 2,536.3 |
| `EGY` | Egypt | Lower-middle | 216.75 | 114,535,772 | 1,892.4 |
| `IND` | India | Lower-middle | 1,945.53 | 1,438,069,596 | 1,352.9 |
| `NGA` | Nigeria | Lower-middle | 41.44 | 227,882,945 | 181.9 |
| `ETH` | Ethiopia | Low | 19.17 | 128,691,692 | 149.0 |
| `COD` | Congo (DRC) | Low | 13.32 | 105,789,731 | 125.9 |

---

## 5. Reconciliation Additivity & YoY Shocks (`src/quality_audit.py`)

- **Additivity check (`outputs/reconciliation_diagnostics.csv`):** Because each of the 7 fuels is reconciled independently via weighted median, the sum of reconciled fuels can diverge slightly from a directly reconciled country total. Across `300` country-years, the maximum residual is **`+7.77%` (`+27.83 TWh`) in `MEX 2021`**, followed by `MEX 2022` (`-3.52%`) and `VEN 2024` (`-2.60%`), confirming that cross-fuel reclassification (`gas` vs `other`) drives non-additivity.
- **YoY continuity audit (`outputs/yoy_shocks.csv`):** `109` fuel series shifts (`>= 5 TWh` and `>= 30%` YoY) are surfaced and tagged between verified grid events (e.g., `JPN 2012 nuclear -137.44 TWh` post-Fukushima, `BRA 2022 gas -44.85 TWh` hydro recovery, `DEU 2023 nuclear` exit) and source-noise candidates requiring review.
