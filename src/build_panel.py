import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from src.config import (
    countries,
    country_map,
    fuels,
    m49_to_iso,
    outputs_dir,
    panel_path,
    raw_dir,
    years,
)

# eia international series prefix -> canonical fuel
eia_ind_map = {
    "30": "coal",
    "31": "gas",
    "33": "hydro",
    "27": "nuclear",
    "37": "wind",
    "116": "solar",
    "32": "petroleum",
    "2890": "other_gas",
    "35": "geothermal",
    "38": "biomass_waste",
    "117": "tide_wave",
    "82": "pumped_hydro",
    "2": "total_net",
}


def load_unsd() -> tuple[pd.DataFrame, dict[tuple[str, int], str], float]:
    df = pd.read_csv(raw_dir / "unsd_energy.csv")
    df["iso3"] = df["REF_AREA"].map(m49_to_iso)
    df = df[df["iso3"].notna() & df["TIME_PERIOD"].between(2010, 2024)].copy()
    # convert gwh (unit_mult=0) to twh
    assert set(df["UNIT_MEASURE"].unique()) == {"GWHR"}
    assert set(df["UNIT_MULT"].unique()) == {0}
    df["twh"] = df["OBS_VALUE"] / 1000.0

    p7000 = (
        df[df["COMMODITY"] == "7000"]
        .pivot_table(index=["iso3", "TIME_PERIOD"], columns="TRANSACTION", values="twh", aggfunc="sum")
        .fillna(0.0)
    )
    p7000t = (
        df[df["COMMODITY"] == "7000T"]
        .pivot_table(index=["iso3", "TIME_PERIOD"], columns="TRANSACTION", values="twh", aggfunc="sum")
        .fillna(0.0)
    )
    status_map = (
        df[(df["COMMODITY"] == "7000") & (df["TRANSACTION"] == "01")]
        .set_index(["iso3", "TIME_PERIOD"])["OBS_STATUS"]
        .fillna("A")
        .to_dict()
    )

    # 01bs (bagasse) is a subset of 01sbf (solid biofuels), so exclude 01bs to prevent double counting
    u_coal = p7000t.get("01CL", 0.0) + p7000t.get("01LB", 0.0) + p7000t.get("01CP", 0.0) + p7000t.get("01PT", 0.0)
    u_gas = p7000t.get("01NG", 0.0) + p7000t.get("01MG", 0.0)
    u_other_thermal = (
        p7000t.get("01DL", 0.0)
        + p7000t.get("01RF", 0.0)
        + p7000t.get("01PP", 0.0)
        + p7000t.get("01CR", 0.0)
        + p7000t.get("01OS", 0.0)
        + p7000t.get("01BI", 0.0)
        + p7000t.get("01RW", 0.0)
        + p7000t.get("01SBF", 0.0)
        + p7000t.get("01LBF", 0.0)
        + p7000t.get("01NRW", 0.0)
    )
    thermal_total = p7000.get("015C", 0.0) + p7000.get("016C", 0.0)
    max_thermal_diff = float((thermal_total - (u_coal + u_gas + u_other_thermal)).abs().max())
    assert max_thermal_diff < 0.01, f"unsd thermal balance mismatch: {max_thermal_diff}"

    out = pd.DataFrame(
        {
            "iso3": p7000.index.get_level_values(0),
            "year": p7000.index.get_level_values(1).astype(int),
            "coal": u_coal.values,
            "gas": u_gas.values,
            "hydro": (p7000.get("015HY", 0.0) + p7000.get("016HY", 0.0)).values,
            "nuclear": (p7000.get("015N", 0.0) + p7000.get("016N", 0.0)).values,
            "wind": (p7000.get("015W", 0.0) + p7000.get("016W", 0.0)).values,
            "solar": (p7000.get("015S", 0.0) + p7000.get("016S", 0.0)).values,
            "other": (
                u_other_thermal
                + p7000.get("015G", 0.0)
                + p7000.get("016G", 0.0)
                + p7000.get("015O", 0.0)
                + p7000.get("016O", 0.0)
            ).values,
            "unsd_gross_01": p7000.get("01", 0.0).values,
            "unsd_net_019": p7000.get("019", 0.0).values,
            "unsd_autoproducer_c": p7000.get("016C", 0.0).values,
        }
    )
    out["total"] = out[fuels].sum(axis=1)
    return out, status_map, max_thermal_diff


def load_ember() -> pd.DataFrame:
    df = pd.read_csv(raw_dir / "ember_yearly_electricity.csv")
    sub = df[
        (df["Area type"] == "Country or economy")
        & (df["ISO 3 code"].isin(country_map))
        & (df["Year"].between(2010, 2024))
        & (~df["Is aggregated source"])
    ].copy()
    piv = (
        sub.pivot_table(
            index=["ISO 3 code", "Year"],
            columns="Electricity source",
            values="Generation (TWh)",
            aggfunc="sum",
        )
        .fillna(0.0)
    )
    out = pd.DataFrame(
        {
            "iso3": piv.index.get_level_values(0),
            "year": piv.index.get_level_values(1).astype(int),
            "coal": piv.get("Coal", 0.0).values,
            "gas": piv.get("Gas", 0.0).values,
            "hydro": piv.get("Hydro", 0.0).values,
            "nuclear": piv.get("Nuclear", 0.0).values,
            "wind": piv.get("Wind", 0.0).values,
            "solar": piv.get("Solar", 0.0).values,
            "other": (piv.get("Other fossil", 0.0) + piv.get("Bioenergy", 0.0) + piv.get("Other renewables", 0.0)).values,
        }
    )
    out["total"] = out[fuels].sum(axis=1)
    return out


def load_eia() -> pd.DataFrame:
    rows = []
    with zipfile.ZipFile(raw_dir / "eia_intl.zip") as zf:
        with zf.open(zf.namelist()[0]) as f:
            for line in f:
                obj = json.loads(line)
                parts = obj.get("series_id", "").split("-")
                # keep only standard iso3 national net series; exclude wp* aggregates and ddr/deuw
                if len(parts) == 4 and parts[1] == "12" and parts[2] in country_map and parts[3] == "BKWH.A":
                    ind = parts[0].split(".")[1]
                    if ind in eia_ind_map:
                        for yr_str, val in obj.get("data", []):
                            yr = int(yr_str)
                            if 2010 <= yr <= 2024 and val not in (None, "--", "NA", "W", "s", "(s)"):
                                rows.append((parts[2], yr, eia_ind_map[ind], float(val)))
    raw = pd.DataFrame(rows, columns=["iso3", "year", "fuel", "val"])
    piv = raw.pivot_table(index=["iso3", "year"], columns="fuel", values="val", aggfunc="sum").fillna(0.0)
    out = pd.DataFrame(
        {
            "iso3": piv.index.get_level_values(0),
            "year": piv.index.get_level_values(1).astype(int),
            "coal": piv.get("coal", 0.0).values,
            "gas": piv.get("gas", 0.0).values,
            "hydro": piv.get("hydro", 0.0).values,
            "nuclear": piv.get("nuclear", 0.0).values,
            "wind": piv.get("wind", 0.0).values,
            "solar": piv.get("solar", 0.0).values,
            "other": (
                piv.get("petroleum", 0.0)
                + piv.get("other_gas", 0.0)
                + piv.get("geothermal", 0.0)
                + piv.get("biomass_waste", 0.0)
                + piv.get("tide_wave", 0.0)
            ).values,
            "pumped_hydro_net": piv.get("pumped_hydro", 0.0).values,
        }
    )
    out["total"] = out[fuels].sum(axis=1)
    return out


def audit_owid_vs_ember(ember_df: pd.DataFrame) -> dict[str, dict[str, float]]:
    owid = pd.read_csv(raw_dir / "owid_energy_audit.csv")
    owid_sub = owid[owid["iso_code"].isin(country_map) & owid["year"].between(2010, 2024)]
    merged = ember_df.merge(owid_sub, left_on=["iso3", "year"], right_on=["iso_code", "year"])
    col_pairs = [
        ("coal", "coal_electricity"),
        ("gas", "gas_electricity"),
        ("hydro", "hydro_electricity"),
        ("nuclear", "nuclear_electricity"),
        ("wind", "wind_electricity"),
        ("solar", "solar_electricity"),
    ]
    stats = {}
    for e_col, o_col in col_pairs:
        pair = merged[[e_col, o_col]].dropna()
        diff = (pair[e_col] - pair[o_col]).abs()
        stats[e_col] = {
            "n": int(len(pair)),
            "exact_match_within_0_01_twh": int((diff <= 0.01).sum()),
            "match_rate_pct": round(float(100.0 * (diff <= 0.01).mean()), 2),
        }
    return stats


def weighted_median(values: list[float], weights: list[float]) -> float:
    pairs = sorted(zip(values, weights), key=lambda x: x[0])
    total_w = sum(w for _, w in pairs)
    cutoff = 0.5 * total_w
    acc = 0.0
    for i, (val, w) in enumerate(pairs):
        acc += w
        if acc > cutoff:
            return float(val)
        if abs(acc - cutoff) < 1e-12 and i + 1 < len(pairs):
            return 0.5 * (float(val) + float(pairs[i + 1][0]))
    return float(pairs[-1][0])


def build_all() -> None:
    outputs_dir.mkdir(parents=True, exist_ok=True)
    unsd_df, unsd_status_map, max_thermal_diff = load_unsd()
    ember_df = load_ember()
    eia_df = load_eia()
    owid_audit = audit_owid_vs_ember(ember_df)

    grid = pd.MultiIndex.from_product([sorted(country_map), years], names=["iso3", "year"]).to_frame(index=False)
    m = (
        grid.merge(ember_df, on=["iso3", "year"], how="left")
        .merge(eia_df, on=["iso3", "year"], how="left", suffixes=("_emb", "_eia"))
        .merge(unsd_df, on=["iso3", "year"], how="left")
    )
    for col in fuels + ["total"]:
        m = m.rename(columns={col: f"{col}_unsd"})

    # transformation & harmonisation per country-year
    tx_rows = []
    panel_rows = []
    discrepancy_rows = []
    sensitivity_rows = []

    for _, r in m.iterrows():
        iso = r["iso3"]
        yr = int(r["year"])
        cmeta = country_map[iso]
        ug = float(r["unsd_gross_01"])
        un = float(r["unsd_net_019"])
        et_raw = float(r["total_eia"])
        mt_raw = float(r["total_emb"]) if pd.notna(r["total_emb"]) else np.nan
        ut_raw = float(r["total_unsd"])
        emb_avail = pd.notna(mt_raw)
        u_status = unsd_status_map.get((iso, yr), "A")

        ratio = min(max(ug / un, 1.0), 1.15) if un > 0 else 1.0
        # selective gross-up: only adjust when unsd shows real own use and eia aligns closer to net than gross
        if ratio > 1.015 and abs(et_raw - un) < abs(et_raw - ug):
            f_eia = ratio
            eia_basis_rule = "scaled_net_to_gross"
        else:
            f_eia = 1.0
            eia_basis_rule = "unscaled_already_gross_aligned"

        # ember ingests eia net directly for usa
        if iso == "USA" and emb_avail and ratio > 1.015 and abs(mt_raw - un) < abs(mt_raw - ug):
            f_emb = ratio
            emb_basis_rule = "scaled_usa_eia_net_to_gross"
        else:
            f_emb = 1.0
            emb_basis_rule = "gross_reported" if emb_avail else "missing"

        # detect country-year dependency links prior to gross adjustment
        eia_emb_copy = emb_avail and (
            sum(abs(r[f"{fl}_emb"] - r[f"{fl}_eia"]) for fl in fuels) <= max(0.25, 0.004 * mt_raw)
        )
        eia_unsd_copy = sum(abs(r[f"{fl}_eia"] - r[f"{fl}_unsd"]) for fl in fuels) <= max(0.25, 0.004 * ut_raw)
        emb_unsd_copy = emb_avail and (
            sum(abs(r[f"{fl}_emb"] - r[f"{fl}_unsd"]) for fl in fuels) <= max(0.25, 0.004 * mt_raw)
        )

        # build independent source clusters via union-find
        nodes = ["eia", "unsd"] + (["emb"] if emb_avail else [])
        parent = {x: x for x in nodes}

        def find(x: str) -> str:
            while parent[x] != x:
                x = parent[x]
            return x

        def union(a: str, b: str) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra

        if eia_emb_copy or (iso == "USA" and emb_avail):
            union("eia", "emb")
        if eia_unsd_copy:
            union("eia", "unsd")
        if emb_unsd_copy:
            union("emb", "unsd")

        clusters: dict[str, list[str]] = {}
        for n in nodes:
            clusters.setdefault(find(n), []).append(n)
        n_indep_cy = len(clusters)

        tx_rows.append(
            {
                "iso3": iso,
                "year": yr,
                "eia_gross_factor": round(f_eia, 4),
                "eia_rule": eia_basis_rule,
                "ember_gross_factor": round(f_emb, 4),
                "ember_rule": emb_basis_rule,
                "unsd_obs_status": u_status,
                "n_independent_clusters": n_indep_cy,
                "cluster_groups": "|".join("+".join(v) for v in clusters.values()),
            }
        )

        # compare total spread & fuel l1 across harmonised sources
        eia_h_tot = et_raw * f_eia
        emb_h_tot = mt_raw * f_emb if emb_avail else np.nan
        tots = [x for x in [emb_h_tot, eia_h_tot, ut_raw] if pd.notna(x)]
        mean_tot = float(np.mean(tots))
        tot_spread_twh = float(max(tots) - min(tots))
        tot_spread_pct = 100.0 * tot_spread_twh / mean_tot if mean_tot > 0 else 0.0

        # sensitivity check for decisions.md q3 (blanket +5% eia vs selective vs unadjusted)
        raw_tots = [x for x in [mt_raw, et_raw, ut_raw] if pd.notna(x)]
        blanket_tots = [x for x in [mt_raw * f_emb, et_raw * 1.05, ut_raw] if pd.notna(x)]
        sensitivity_rows.append(
            {
                "iso3": iso,
                "year": yr,
                "raw_spread_twh": round(float(max(raw_tots) - min(raw_tots)), 3),
                "selective_spread_twh": round(tot_spread_twh, 3),
                "blanket_5pct_spread_twh": round(float(max(blanket_tots) - min(blanket_tots)), 3),
            }
        )

        l1_post = 0.0
        max_fuel_gap = 0.0
        max_fuel_name = ""
        for fl in fuels:
            vals_h = {
                "eia": float(r[f"{fl}_eia"]) * f_eia,
                "unsd": float(r[f"{fl}_unsd"]),
            }
            if emb_avail:
                vals_h["emb"] = float(r[f"{fl}_emb"]) * f_emb

            spread_fl = max(vals_h.values()) - min(vals_h.values())
            l1_post += spread_fl
            if spread_fl > max_fuel_gap:
                max_fuel_gap = spread_fl
                max_fuel_name = fl

            # pick one representative value & reliability weight per independent cluster
            cluster_reps = []
            cluster_weights = []
            for members in clusters.values():
                # inside a merged cluster, prefer unsd(A) > ember > eia > unsd(E)
                ordered = sorted(
                    members,
                    key=lambda k: (
                        0 if (k == "unsd" and u_status == "A") else 1 if k == "emb" else 2 if k == "eia" else 3
                    ),
                )
                chosen = ordered[0]
                rep_val = vals_h[chosen]
                w = 0.5 if (chosen == "unsd" and u_status == "E") else 1.0
                cluster_reps.append(rep_val)
                cluster_weights.append(w)

            n_indep = len(cluster_reps)
            reconciled = weighted_median(cluster_reps, cluster_weights)

            if n_indep == 1:
                if reconciled == 0.0:
                    u_low, u_high = 0.0, 0.0
                    flag = "single_source_structural_zero"
                else:
                    # wider uncertainty band required when only 1 independent source backs the row
                    half_pct = 0.15 if (yr == 2024 or u_status == "E") else 0.12
                    delta = max(reconciled * half_pct, 0.2)
                    u_low = max(0.0, reconciled - delta)
                    u_high = reconciled + delta
                    flag = "single_source_2024_provisional" if yr == 2024 else "single_independent_source"
                method = f"single_cluster_median({clusters[list(clusters.keys())[0]][0]})"
            else:
                u_low = max(0.0, min(cluster_reps))
                u_high = max(cluster_reps)
                if u_status == "E" and reconciled > 0:
                    # slightly widen if unsd estimate is included
                    pad = 0.02 * reconciled
                    u_low = max(0.0, min(u_low, reconciled - pad))
                    u_high = max(u_high, reconciled + pad)
                rel_spread = (u_high - u_low) / reconciled if reconciled > 0.5 else 0.0
                if not emb_avail:
                    flag = "partial_coverage_ember_missing"
                elif u_status == "E":
                    flag = "includes_unsd_estimate"
                elif rel_spread > 0.15 and (u_high - u_low) >= 1.0:
                    flag = "high_disagreement"
                else:
                    flag = "reconciled_multi_source"
                method = "quality_weighted_cluster_median"

            panel_rows.append(
                {
                    "country_iso3": iso,
                    "country_name": cmeta["name"],
                    "income_group": cmeta["income_group"],
                    "year": yr,
                    "source_type": fl,
                    "value_reconciled": round(reconciled, 3),
                    "uncertainty_low": round(u_low, 3),
                    "uncertainty_high": round(u_high, 3),
                    "n_independent_sources": n_indep,
                    "method": method,
                    "flag": flag,
                    "_ember_twh": round(vals_h["emb"], 3) if emb_avail else np.nan,
                    "_eia_harm_twh": round(vals_h["eia"], 3),
                    "_unsd_twh": round(vals_h["unsd"], 3),
                }
            )

        discrepancy_rows.append(
            {
                "country_iso3": iso,
                "country_name": cmeta["name"],
                "year": yr,
                "ember_twh": round(emb_h_tot, 2) if pd.notna(emb_h_tot) else np.nan,
                "eia_harm_twh": round(eia_h_tot, 2),
                "unsd_twh": round(ut_raw, 2),
                "tot_spread_twh": round(tot_spread_twh, 2),
                "tot_spread_pct": round(tot_spread_pct, 2),
                "fuel_l1_twh": round(l1_post, 2),
                "fuel_l1_pct": round(100.0 * l1_post / mean_tot if mean_tot > 0 else 0.0, 2),
                "largest_fuel_gap": f"{max_fuel_name} ({max_fuel_gap:.2f} TWh)",
                "n_independent_clusters": n_indep_cy,
                "unsd_obs_status": u_status,
            }
        )

    full_df = pd.DataFrame(panel_rows)
    panel_cols = [
        "country_iso3",
        "country_name",
        "income_group",
        "year",
        "source_type",
        "value_reconciled",
        "uncertainty_low",
        "uncertainty_high",
        "n_independent_sources",
        "method",
        "flag",
    ]
    panel_out = full_df[panel_cols].copy()
    panel_out.to_csv(panel_path, index=False)

    full_df.to_csv(outputs_dir / "source_comparison.csv", index=False)
    pd.DataFrame(tx_rows).to_csv(outputs_dir / "transformation_log.csv", index=False)
    disc_df = pd.DataFrame(discrepancy_rows).sort_values("fuel_l1_pct", ascending=False).reset_index(drop=True)
    disc_df.to_csv(outputs_dir / "discrepancy_ranked.csv", index=False)
    sens_df = pd.DataFrame(sensitivity_rows)
    sens_df.to_csv(outputs_dir / "harmonisation_sensitivity.csv", index=False)

    # bonus sanity check: reconciled total electricity per capita (kwh/person) vs world bank population
    with zipfile.ZipFile(raw_dir / "worldbank_population.zip") as zf:
        pop_fn = [n for n in zf.namelist() if n.startswith("API_SP.POP.TOTL")][0]
        with zf.open(pop_fn) as f:
            pop = pd.read_csv(f, skiprows=4)
    pop_long = (
        pop[pop["Country Code"].isin(country_map)]
        .melt(id_vars=["Country Code"], value_vars=[str(y) for y in years], var_name="year", value_name="population")
        .rename(columns={"Country Code": "iso3"})
    )
    pop_long["year"] = pop_long["year"].astype(int)
    tot_reconciled = (
        panel_out.groupby(["country_iso3", "country_name", "income_group", "year"], as_index=False)["value_reconciled"]
        .sum()
        .rename(columns={"country_iso3": "iso3", "value_reconciled": "total_reconciled_twh"})
    )
    bonus = tot_reconciled.merge(pop_long, on=["iso3", "year"], how="left")
    bonus["kwh_per_capita"] = (bonus["total_reconciled_twh"] * 1e9 / bonus["population"]).round(1)
    bonus.to_csv(outputs_dir / "bonus_per_capita_check.csv", index=False)

    # answer requirement 7 questions across sources and reconciled panel
    q7 = compute_q7(full_df, panel_out)
    q7["audit"] = {
        "unsd_max_thermal_balance_diff_twh": round(max_thermal_diff, 6),
        "owid_vs_ember_exact_match": owid_audit,
        "panel_rows": int(len(panel_out)),
        "single_source_rows": int((panel_out["n_independent_sources"] == 1).sum()),
        "single_source_nonzero_rows": int(
            ((panel_out["n_independent_sources"] == 1) & (panel_out["value_reconciled"] > 0)).sum()
        ),
        "sensitivity_usa_mean_raw_spread_twh": round(float(sens_df[sens_df["iso3"] == "USA"]["raw_spread_twh"].mean()), 2),
        "sensitivity_usa_mean_selective_spread_twh": round(float(sens_df[sens_df["iso3"] == "USA"]["selective_spread_twh"].mean()), 2),
        "sensitivity_chn_2024_raw_spread_twh": round(float(sens_df[(sens_df["iso3"] == "CHN") & (sens_df["year"] == 2024)]["raw_spread_twh"].iloc[0]), 2),
        "sensitivity_chn_2024_selective_spread_twh": round(float(sens_df[(sens_df["iso3"] == "CHN") & (sens_df["year"] == 2024)]["selective_spread_twh"].iloc[0]), 2),
        "sensitivity_chn_2024_blanket5_spread_twh": round(float(sens_df[(sens_df["iso3"] == "CHN") & (sens_df["year"] == 2024)]["blanket_5pct_spread_twh"].iloc[0]), 2),
    }
    (outputs_dir / "q7_answers.json").write_text(json.dumps(q7, indent=2), encoding="utf-8")
    print(f"built {panel_path} ({len(panel_out)} rows)")
    print(json.dumps(q7["audit"], indent=2))


def compute_q7(full_df: pd.DataFrame, panel_out: pd.DataFrame) -> dict:
    # q7(a): fastest 5 solar+wind share growth 2015 -> 2023 by source & reconciled bounds
    sw_by_src = {}
    for col, label in [
        ("value_reconciled", "reconciled"),
        ("_ember_twh", "ember"),
        ("_eia_harm_twh", "eia_harmonised"),
        ("_unsd_twh", "unsd"),
    ]:
        sub = full_df[full_df["year"].isin([2015, 2023])].copy()
        tot = sub.groupby(["country_iso3", "year"])[col].sum().rename("tot")
        sw = sub[sub["source_type"].isin(["solar", "wind"])].groupby(["country_iso3", "year"])[col].sum().rename("sw")
        joined = pd.concat([tot, sw], axis=1).reset_index()
        joined["share_pct"] = 100.0 * joined["sw"] / joined["tot"]
        piv = joined.pivot(index="country_iso3", columns="year", values="share_pct")
        growth = (piv[2023] - piv[2015]).sort_values(ascending=False)
        sw_by_src[label] = [{"iso3": k, "pp_change": round(float(v), 2)} for k, v in growth.head(7).items()]

    # uncertainty interval on solar+wind share growth using min/max across independent sources
    sub_all = full_df[full_df["year"].isin([2015, 2023])].copy()
    tot_rec = sub_all.groupby(["country_iso3", "year"])["value_reconciled"].sum()
    sw_low = sub_all[sub_all["source_type"].isin(["solar", "wind"])].groupby(["country_iso3", "year"])["uncertainty_low"].sum()
    sw_high = sub_all[sub_all["source_type"].isin(["solar", "wind"])].groupby(["country_iso3", "year"])["uncertainty_high"].sum()
    # propagate conservative growth range [min_2023 - max_2015, max_2023 - min_2015]
    s_low_15 = 100.0 * sw_low.xs(2015, level=1) / tot_rec.xs(2015, level=1)
    s_high_15 = 100.0 * sw_high.xs(2015, level=1) / tot_rec.xs(2015, level=1)
    s_low_23 = 100.0 * sw_low.xs(2023, level=1) / tot_rec.xs(2023, level=1)
    s_high_23 = 100.0 * sw_high.xs(2023, level=1) / tot_rec.xs(2023, level=1)
    sw_uncert = {}
    for iso in sorted(country_map):
        sw_uncert[iso] = {
            "growth_low_pp": round(float(s_low_23[iso] - s_high_15[iso]), 2),
            "growth_high_pp": round(float(s_high_23[iso] - s_low_15[iso]), 2),
        }

    # q7(b): coal share disagreement across sources
    coal_records = []
    tot_src = full_df.groupby(["country_iso3", "year"])[["_ember_twh", "_eia_harm_twh", "_unsd_twh"]].sum()
    coal_only = full_df[full_df["source_type"] == "coal"].set_index(["country_iso3", "year"])[
        ["_ember_twh", "_eia_harm_twh", "_unsd_twh"]
    ]
    for idx in coal_only.index:
        c_row = coal_only.loc[idx]
        t_row = tot_src.loc[idx]
        shares = {}
        for col, name in [("_ember_twh", "ember"), ("_eia_harm_twh", "eia_harm"), ("_unsd_twh", "unsd")]:
            if pd.notna(c_row[col]) and t_row[col] > 0:
                shares[name] = 100.0 * float(c_row[col]) / float(t_row[col])
        coal_records.append(
            {
                "iso3": idx[0],
                "year": int(idx[1]),
                "spread_pp": round(max(shares.values()) - min(shares.values()), 2),
                **{f"{k}_share_pct": round(v, 2) for k, v in shares.items()},
            }
        )
    cdf = pd.DataFrame(coal_records)
    coal_by_country = (
        cdf.groupby("iso3")["spread_pp"]
        .agg(["mean", "max"])
        .sort_values("mean", ascending=False)
        .round(2)
        .reset_index()
        .to_dict(orient="records")
    )

    # q7(c): south africa 2023 solar vs wind winner flips by source
    zaf23 = full_df[(full_df["country_iso3"] == "ZAF") & (full_df["year"] == 2023) & (full_df["source_type"].isin(["solar", "wind"]))][
        ["source_type", "value_reconciled", "uncertainty_low", "uncertainty_high", "_ember_twh", "_eia_harm_twh", "_unsd_twh"]
    ].to_dict(orient="records")

    return {
        "q7a_solar_wind_growth_2015_2023": sw_by_src,
        "q7a_growth_uncertainty_pp": sw_uncert,
        "q7b_coal_share_top_unreliable_countries": coal_by_country[:8],
        "q7b_coal_share_worst_years": cdf.sort_values("spread_pp", ascending=False).head(8).to_dict(orient="records"),
        "q7c_zaf_2023_solar_vs_wind": zaf23,
    }


if __name__ == "__main__":
    build_all()
