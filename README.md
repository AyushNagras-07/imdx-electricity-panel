# IMDX Yearly Electricity Generation Panel (2010–2024)

Reproducible, licence-clean country-year-fuel electricity generation dataset (`panel.csv`) covering **20 countries** across income levels from **2010 to 2024** (`7` fuel types, gross `TWh`), built from **Ember**, **U.S. EIA International Bulk (`INTL.zip`)**, and **UNSD (`DF_UNDATA_ENERGY`)**, audited against **Our World in Data** (non-independent) and **World Bank Population** (bonus sanity check).

---

## Quick Start (`make run`)

Run from a clean clone (no API keys or secrets needed; `data/raw/*` are git-ignored and downloaded automatically on first run):

```bash
cp .env.example .env   # optional; defaults work out of the box
make setup             # installs pandas, numpy, pillow
make run               # fetch -> build panel.csv -> audit qa -> charts -> sqlite checks -> unittest
python3 -m src.inspect_panel MEX 2020   # inspect any country or country-year side by side
```

Using Docker:
```bash
make docker-run
```

---

## Repository Structure

- `panel.csv` — Final reconciled dataset (`2,100` rows: 20 countries × 15 years × 7 sources) with `uncertainty_low`, `uncertainty_high`, `n_independent_sources`, `method`, and `flag`.
- `src/fetch_sources.py` — Downloads public raw files into `data/raw/` and writes SHA-256 checksums + retrieval timestamps to `data/raw/manifest.json`.
- `src/build_panel.py` — Cleans, standardizes aliases/units, runs conditional net→gross harmonisation, clusters non-independent feeds, computes discrepancies, reconciles `panel.csv`, runs the bonus per-capita check, and answers Questions 7(a)–(c).
- `src/make_charts.py` — Generates `docs/source_lineage.png` and `outputs/fig_discrepancy_and_q7.png`.
- `src/quality_audit.py` — Computes fuel-sum additivity diagnostics (`outputs/reconciliation_diagnostics.csv`) and YoY shock flags (`outputs/yoy_shocks.csv`).
- `src/sql_checks.py` & `sql/checks.sql` — Loads `panel.csv` into SQLite to cross-verify uniqueness, bounds, single-source widths, and Q7(a) rankings in SQL.
- `src/inspect_panel.py` — CLI helper to compare reconciled vs source-level values for any country-year.
- `tests/test_panel.py` — Automated schema, uncertainty-bound, single-source wide-band, and artifact assertions.
- `docs/source_audit.md` — 20-country selection rationale, exact licence texts, SHA-256 hashes, definitions, and OWID independence verification.
- `docs/transformation_log.md` — Full transformation rules, UNSD `01BS` / `01CR` fixes, and gross/net harmonisation logic.
- `docs/discrepancy_and_analysis.md` — Top 10 discrepancies, primary-cited root causes (`MEX`, `VNM`, `NGA`/`VEN`), answers to Questions 7(a)–(c), and Bonus per-capita audit.
- `decisions.md` — Answers to Questions Q1–Q5 and transparent AI usage log (3 real errors caught & fixed).
- `LICENSE`, `NOTICE`, `DATASET_CARD.md`, `LIMITS.md` — Commercial release licensing, third-party attributions, dataset card, and data boundaries.

---

## Requirements Coverage Table

| Requirement | Status | Where Implemented / Verified |
| :--- | :---: | :--- |
| 1. 20 countries (6 required + income mix + >=3 problem cases) | Done | `src/config.py`, `docs/source_audit.md` (includes 7 explicit problem cases) |
| 2. Full source audit (URL, date, hash, licence text, gross/net, time basis, units) | Done | `data/raw/manifest.json`, `docs/source_audit.md` |
| 3. Independence check & source-lineage diagram | Done | `docs/source_lineage.png`, union-find clustering in `src/build_panel.py`, `docs/source_audit.md` |
| 4. Harmonisation, transformation log, reproducible `make run` | Done | `docs/transformation_log.md`, `outputs/transformation_log.csv`, `Makefile`, `Dockerfile` |
| 5. Discrepancy ranking (Top 10) & 3 primary-cited root causes | Done | `outputs/discrepancy_ranked.csv`, `docs/discrepancy_and_analysis.md` |
| 6. Reconciled `panel.csv` with non-naive rule & wide single-source bands | Done | `panel.csv`, `tests/test_panel.py` (tested) |
| 7. Three planning questions (a, b, c) answered with uncertainty | Done | `outputs/q7_answers.json`, `outputs/fig_discrepancy_and_q7.png`, `docs/discrepancy_and_analysis.md` |
| 8. `LICENSE`, `NOTICE`, `DATASET_CARD.md` & Energy Institute exclusion | Done | Root files (`LICENSE`, `NOTICE`, `DATASET_CARD.md`) |
| 9. `LIMITS.md` (half-page data boundaries & single-source meaning) | Done | `LIMITS.md` |
| Bonus: Per-capita sanity check vs independent population (`SP.POP.TOTL`) | Done | `outputs/bonus_per_capita_check.csv`, `docs/discrepancy_and_analysis.md` |
| Decisions (`Q1–Q5`), AI log (3 errors caught), clean-clone run check | Done | `decisions.md`, verified clean-clone execution & `pytest` |

---

## Stand-Ins and Assumptions Table

| Assumption / Stand-In | Reason | Impact & Risk |
| :--- | :--- | :--- |
| **Conditional UNSD gross/net scaling** (`UNSD_gross / UNSD_net` only where `r > 1.015` and EIA closer to net) | EIA labels all series `"net"`, yet echoes China gross NBS (`UNSD 0927=0`). | Fixes `USA` (`233.9 -> 36.2 TWh` spread) while avoiding `+498 TWh` false China inflation; assumes UNSD plant own-use applies uniformly across fuels within a country. |
| **Exclude Energy Institute raw data** | EI portal requires registration, blocks bots (`HTTP 403`), and restricts table redistribution + Platts data. | Keeps `panel.csv` 100% redistributable for IMDX; leaves 2-cluster ties without a 4th independent vote in a few countries (`MEX`, `JPN`). |
| **Row clustering threshold** (`L1 <= max(0.25 TWh, 0.4% total)` + documented `USA: Ember~EIA`) | Ember methodology pulls EIA or national sources verbatim for several grids without tagging provenance per cell. | Prevents double-counting echoed estimates; could treat two coincidentally close independent grids (`0.25 TWh`) as one cluster in small countries. |
| **Single-cluster uncertainty band (`±12%`, or `±15%` for 2024 / `'E'`)** | Single independent clusters show `0` cross-source variance unless widened explicitly. | Honest communication of single-source risk (`106` non-zero rows flagged), though symmetric bounds approximate asymmetric estimation errors. |
| **Equal-weight tie interpolation with `UNSD 'E' = 0.5`** | Prevents systematic downward bias when 2 equal-weight clusters exist while discounting Secretariat estimates. | In `NGA`, midpoint splits the difference between grid-only (`EIA`) and grid+autoproducer (`UNSD`) boundaries. |
| **What was NOT executed in Docker:** | `make run`, `fetch_sources.py`, `build_panel.py`, `make_charts.py`, and `unittest` were all executed and passed natively on Linux (`Python 3.12`); `make docker-run` (`Dockerfile`) was written and checked by inspection but **not built/executed inside Docker daemon**. | Reproducibility tested directly via fresh directory run (`make run`), while container build remains unexecuted. |
