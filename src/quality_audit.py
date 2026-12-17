import pandas as pd

from src.build_panel import weighted_median
from src.config import outputs_dir, panel_path

# documented real-world grid shifts to distinguish structural events from reporting noise
known_events = {
    ("DEU", 2023, "nuclear"): "scheduled nuclear phase-out (isar 2, emsland, neckarwestheim 2)",
    ("DEU", 2022, "nuclear"): "pre-shutdown nuclear reduction",
    ("JPN", 2011, "nuclear"): "post-fukushima nuclear shutdowns",
    ("JPN", 2012, "nuclear"): "full-year fukushima nuclear offline",
    ("JPN", 2012, "other"): "emergency crude-oil thermal burn (01cr)",
    ("BRA", 2021, "gas"): "2021 hydro drought thermal dispatch spike",
    ("BRA", 2022, "gas"): "post-drought hydro recovery displacing gas",
    ("VNM", 2019, "solar"): "2019 feed-in-tariff solar surge",
    ("VNM", 2020, "solar"): "2020 rooftop solar capacity boom",
    ("VNM", 2021, "solar"): "full-year 2020-21 solar capacity generation",
    ("GBR", 2020, "coal"): "uk coal retirement acceleration",
    ("GBR", 2024, "coal"): "ratcliffe-on-soar final uk coal closure",
    ("UKR", 2022, "nuclear"): "russian invasion & znpp shutdown",
    ("UKR", 2022, "coal"): "wartime grid damage & occupied thermal plants",
}


def build_additivity_diagnostics(panel: pd.DataFrame, comp: pd.DataFrame, tx: pd.DataFrame) -> pd.DataFrame:
    tx_idx = tx.set_index(["iso3", "year"])
    fuel_sums = panel.groupby(["country_iso3", "country_name", "year"], as_index=False)["value_reconciled"].sum()
    fuel_sums = fuel_sums.rename(columns={"value_reconciled": "reconciled_fuel_sum_twh"})

    src_tots = comp.groupby(["country_iso3", "year"], as_index=False)[
        ["_ember_twh", "_eia_harm_twh", "_unsd_twh"]
    ].sum(min_count=1)
    merged = fuel_sums.merge(src_tots, on=["country_iso3", "year"], how="left")

    rows = []
    for _, r in merged.iterrows():
        iso = r["country_iso3"]
        yr = int(r["year"])
        meta = tx_idx.loc[(iso, yr)]
        u_status = str(meta["unsd_obs_status"])
        groups = str(meta["cluster_groups"]).split("|")

        tot_map = {"eia": r["_eia_harm_twh"], "unsd": r["_unsd_twh"]}
        if pd.notna(r["_ember_twh"]):
            tot_map["emb"] = r["_ember_twh"]

        c_vals, c_weights = [], []
        for g in groups:
            members = g.split("+")
            ordered = sorted(
                members,
                key=lambda k: (
                    0 if (k == "unsd" and u_status == "A") else 1 if k == "emb" else 2 if k == "eia" else 3
                ),
            )
            chosen = ordered[0]
            c_vals.append(float(tot_map[chosen]))
            c_weights.append(0.5 if (chosen == "unsd" and u_status == "E") else 1.0)

        tot_rec = weighted_median(c_vals, c_weights)
        f_sum = float(r["reconciled_fuel_sum_twh"])
        gap = f_sum - tot_rec
        gap_pct = 100.0 * gap / tot_rec if tot_rec > 0 else 0.0
        rows.append(
            {
                "country_iso3": iso,
                "country_name": r["country_name"],
                "year": yr,
                "reconciled_fuel_sum_twh": round(f_sum, 3),
                "reconciled_total_twh": round(tot_rec, 3),
                "additivity_gap_twh": round(gap, 3),
                "additivity_gap_pct": round(gap_pct, 3),
            }
        )
    return pd.DataFrame(rows)


def build_yoy_shocks(panel: pd.DataFrame) -> pd.DataFrame:
    df = panel.sort_values(["country_iso3", "source_type", "year"]).copy()
    df["prev_val"] = df.groupby(["country_iso3", "source_type"])["value_reconciled"].shift(1)
    df["yoy_delta_twh"] = df["value_reconciled"] - df["prev_val"]
    df["yoy_pct"] = pd.to_numeric(
        100.0 * df["yoy_delta_twh"] / df["prev_val"].replace({0.0: float("nan")}),
        errors="coerce",
    )

    shocks = df[
        df["prev_val"].notna()
        & (df["yoy_delta_twh"].abs() >= 5.0)
        & ((df["yoy_pct"].abs() >= 30.0) | (df["prev_val"] < 1.0))
    ].copy()

    def classify(row) -> str:
        key = (row["country_iso3"], int(row["year"]), row["source_type"])
        if key in known_events:
            return f"verified_event: {known_events[key]}"
        if "high_disagreement" in str(row["flag"]) or "estimate" in str(row["flag"]) or "single" in str(row["flag"]):
            return "review_source_noise"
        return "unannotated_structural_shift"

    shocks["classification"] = shocks.apply(classify, axis=1)
    cols = [
        "country_iso3",
        "country_name",
        "year",
        "source_type",
        "prev_val",
        "value_reconciled",
        "yoy_delta_twh",
        "yoy_pct",
        "flag",
        "classification",
    ]
    return shocks[cols].sort_values("yoy_delta_twh", key=lambda s: s.abs(), ascending=False).round(2)


def run_quality_audit() -> None:
    panel = pd.read_csv(panel_path)
    comp = pd.read_csv(outputs_dir / "source_comparison.csv")
    tx = pd.read_csv(outputs_dir / "transformation_log.csv")

    diag = build_additivity_diagnostics(panel, comp, tx)
    diag.to_csv(outputs_dir / "reconciliation_diagnostics.csv", index=False)

    shocks = build_yoy_shocks(panel)
    shocks.to_csv(outputs_dir / "yoy_shocks.csv", index=False)

    max_gap_row = diag.loc[diag["additivity_gap_pct"].abs().idxmax()]
    print(
        f"additivity diagnostics: max |gap| = {abs(max_gap_row['additivity_gap_pct']):.2f}% "
        f"({max_gap_row['country_iso3']} {int(max_gap_row['year'])}, {max_gap_row['additivity_gap_twh']:+.2f} TWh)"
    )
    print(f"yoy shocks flagged (>=5 TWh & >=30%): {len(shocks)} rows")


if __name__ == "__main__":
    run_quality_audit()
