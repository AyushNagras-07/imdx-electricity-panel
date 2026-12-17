# Source Audit & Country Selection (`docs/source_audit.md`)

## 1. Country Selection (20 Countries Across Income Levels)

Includes the 6 required countries (`IND`, `USA`, `DEU`, `CHN`, `BRA`, `ZAF`), broad representation across all World Bank income tiers, and explicit inclusion of **7 expected problem-prone countries** (`NGA`, `MEX`, `VEN`, `UKR`, `VNM`, `PRY`, `ETH`/`COD`) plus fiscal-year/gross-net edge cases (`JPN`, `AUS`, `POL`).

| ISO3 | UN M49 | Country | Income Group | Selection Rationale & Expected Data Issues |
| :--- | :--- | :--- | :--- | :--- |
| `IND` | `356` | India | Lower-middle | Required; CEA April–March fiscal year reporting + ~200 TWh industrial captive thermal (`016C`) |
| `USA` | `840` | United States | High | Required; EIA & Ember report Net vs UNSD Gross (~200 TWh gap) + negative pumped storage net gen |
| `DEU` | `276` | Germany | High | Required; 2023 nuclear phase-out + Eurostat/AGEB CHP gross/net + legacy `DDR`/`DEUW`/`280` aliases |
| `CHN` | `156` | China | Upper-middle | Required; UNSD reports zero plant own-use (`0927=0`) + mainland vs `HKG`/`MAC`/`TWN` territory splits |
| `BRA` | `076` | Brazil | Upper-middle | Required; Itaipu binational hydro allocation + UNSD sugar bagasse subset (`01BS` vs `01SBF`) |
| `ZAF` | `710` | South Africa | Upper-middle | Required; Eskom load shedding + behind-the-meter rooftop solar missed by UNSD `OBS_STATUS='E'` |
| `JPN` | `392` | Japan | High | Post-Fukushima raw crude oil burn (`01CR`, 55 TWh in 2012) + Apr–Mar FY + `01MG` coal-gas split |
| `GBR` | `826` | United Kingdom | High | Rapid coal exit + major bioenergy/wind shift + ~3% gross/net margin |
| `AUS` | `036` | Australia | High | National reporting uses Jul–Jun fiscal year + rapid rooftop PV growth |
| `POL` | `616` | Poland | High | High coal-plant auxiliary consumption (~9.5% gross/net ratio) + rapid post-2019 solar growth |
| `MEX` | `484` | Mexico | Upper-middle | **Expected problem:** CFE vs SENER/PEMEX private IPP and fuel-oil (`combustoleo`) vs gas boundaries |
| `TUR` | `792` | Turkiye | Upper-middle | UTF-8 diacritic alias (`Türkiye` vs `Turkiye`) + hydro drought/coal swings |
| `PRY` | `600` | Paraguay | Upper-middle | **Expected problem:** 50% Itaipu hydro entitlement exported mostly to Brazil (per-capita distortion) |
| `NGA` | `566` | Nigeria | Lower-middle | **Expected problem:** huge off-grid/autoproducer diesel & gas (`016C`) omitted in EIA/Ember |
| `UKR` | `804` | Ukraine | Lower-middle | **Expected problem:** wartime telemetry shutdown, ZNPP occupation, missing Ember `2023–2024` |
| `VNM` | `704` | Viet Nam | Lower-middle | **Expected problem:** `Viet Nam` alias + `2019` UNSD `OBS_STATUS='E'` thermal/hydro estimate divergence |
| `EGY` | `818` | Egypt | Lower-middle | Gas-heavy grid with early-2010s net/gross discrepancies |
| `ETH` | `231` | Ethiopia | Low | **Expected problem:** >90% hydro + GERD commissioning gaps + source copying (`n_indep=1` years) |
| `COD` | `180` | Congo (DRC) | Low | **Expected problem:** naming alias (`Congo-Kinshasa`) + sparse national reporting |
| `VEN` | `862` | Venezuela | Unclassified | **Expected problem:** statistical & grid collapse causing `16–38%` source divergence |

---

## 2. Primary Source Audit

All SHA-256 hashes and sizes below match `data/raw/manifest.json` (`retrieved_at_utc = 2026-12-17T05:22:18Z`).

| Attribute | Ember Yearly Electricity | U.S. EIA International Bulk (`INTL.zip`) | UNSD Energy Statistics (`DF_UNDATA_ENERGY`) | OWID Energy (`audit only`) | World Bank (`SP.POP.TOTL`, bonus) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **URL** | `https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv` | `https://www.eia.gov/opendata/bulk/INTL.zip` | `https://data.un.org/ws/rest/data/UNSD,DF_UNDATA_ENERGY/...` | `https://nyc3.digitaloceanspaces.com/owid-public/data/energy/owid-energy-data.csv` | `https://api.worldbank.org/v2/en/indicator/SP.POP.TOTL?downloadformat=csv` |
| **SHA-256** | `130295933e12e7918c64a998b71aef07e7c139d470b1c0f520a937a1767b3f81` | `2a79be689b8d93787745b129630b1a5a97365ecb4528381d02da490264628857` | `6953140fc82dffa0f0bac97241b75f8dc0c69986ecd394afa336f08f60c20084` | `04cd66dc71a96fdae02f5c379d00976e0d9644df807898085489e4a9d082c21f` | `49c4d1d14aca1ec98f91ae420efcf8294f47455226e6cc0fb1d3fd58daba68bd` |
| **Size** | `16,149,413` bytes | `24,714,575` bytes | `516,098` bytes | `9,227,319` bytes | `90,306` bytes |
| **Update Schedule** | Annual full release + rolling updates (last-modified `2026-12-01`) | Annual international release + manifest updates | Annual UN Questionnaire cycle + revisions | Periodic snapshots (last-modified `2025-07-17`) | Annual WDI demographic update |
| **Generation Basis** | Primarily **gross** (utilities + autoproducers), **except USA (net)** | **Net generation** (`INTL.*-12`, excludes station use; pumped hydro negative) | Both **gross (`01`)** & **net (`019`)**; separates utility (`015*`) vs autoproducer (`016*`) | Mirrors Ember gross/net | N/A (total population) |
| **Time Basis** | Calendar year (`Jan–Dec`) | Calendar year (`Jan–Dec`) | Calendar year (`Jan–Dec`, national FY harmonized on intake) | Calendar year (`Jan–Dec`) | Mid-year annual total |
| **Units** | `TWh` | `billion kilowatthours` (`BKWH` = `TWh`) | `GWHR` (`1 TWh = 1,000 GWh`, `UNIT_MULT=0`) | `TWh` | Persons |

### Exact Licence Texts Copied From Sources
- **Ember (`https://ember-energy.org/creative-commons/`):**
  > *"Ember content is released under a Creative Commons Attribution Licence (CC-BY-4.0) This means you’re free to share and adapt our work – as long as you credit us. If you would like to use our logo, we ask that you request permission."*
- **U.S. EIA (`https://www.eia.gov/about/copyrights_reuse.php`):**
  > *"U.S. government publications are in the public domain and are not subject to copyright protection. You may use and/or distribute any of our data, files, databases, reports, graphs, charts, and other information products that are on our website or that you receive through our email distribution service. However, if you use or reproduce any of our information products, you should use an acknowledgment, which includes the publication date, such as: 'Source: U.S. Energy Information Administration (Oct 2008).'"*
- **UNdata / UNSD (`https://data.un.org/Host.aspx?Content=UNdataUse`):**
  > *"All data and metadata provided on UN data ’s website are available free of charge and may be copied freely, duplicated and further distributed provided that UN data is cited as the reference."*
- **Energy Institute (Excluded):** Access requires user registration (`statistical-review/data-downloads`), `/terms-and-conditions` returned HTTP `403` to automated clients, and EI terms restrict extensive table reproduction/redistribution without written permission plus third-party S&P Global Platts clauses. Excluded to keep `panel.csv` commercially clean.

---

## 3. Independence Verification & Source-Lineage Diagram

See `docs/source_lineage.png` (`python3 -m src.make_charts`).

How each dependency was verified:
1. **OWID ← Ember (0 independent weight):** `data/raw/owid_codebook.csv` explicitly cites `Ember - Yearly Electricity Data (2026)` across `coal_electricity`, `gas_electricity`, `hydro_electricity`, `nuclear_electricity`, `solar_electricity`, and `wind_electricity`. Quantitative audit in `src/build_panel.py` shows **73.6%–93.6%** exact agreement within `<= 0.01 TWh` (`coal 237/294`, `gas 249/294`, `nuclear 277/296`, `wind 257/295`), with remaining differences solely due to OWID caching a July 2025 Ember vintage vs Ember's December 2026 release.
2. **Ember ↔ EIA verbatim feeds:** Ember's methodology acknowledges EIA as primary input where national monthly feeds are unavailable. Checking per-country fuel-level L1 difference (`sum |Ember - EIA|`) confirms Ember repeats EIA verbatim (`<= 0.25 TWh` or `<= 0.4%`) in **`USA` (net series)**, **`VEN` (2010–2022)**, **`NGA` (2010–2020)**, **`COD` (2010–2020, 2023)**, **`ETH` (2010–2022)**, and **`PRY` (2010–2023)**.
3. **EIA ↔ UNSD shared single feeds:** In `PRY` (`2010–2024`), `COD` (11 years), `ETH` (12 years), and `NGA` (`2018–2019, 2023–2024`), EIA and UNSD echo the same underlying national/Itaipu totals within tolerance. `src/build_panel.py` merges correlated pairs via union-find so copied feeds collapse to `1` independent cluster (`38` of `300` country-years; `266` of `2,100` fuel rows).
