import argparse
import pandas as pd

from src.config import outputs_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect reconciled vs source numbers for a country.")
    parser.add_argument("iso3", help="3-letter ISO country code (e.g. IND, MEX, ZAF)")
    parser.add_argument("year", nargs="?", type=int, help="optional calendar year (2010-2024)")
    args = parser.parse_args()

    iso = args.iso3.upper()
    comp = pd.read_csv(outputs_dir / "source_comparison.csv")
    sub = comp[comp["country_iso3"] == iso]
    if sub.empty:
        raise SystemExit(f"unknown country code: {iso}")

    if args.year is not None:
        sub = sub[sub["year"] == args.year]
        if sub.empty:
            raise SystemExit(f"no data for {iso} in {args.year}")
        cols = [
            "source_type",
            "value_reconciled",
            "uncertainty_low",
            "uncertainty_high",
            "n_independent_sources",
            "flag",
            "_ember_twh",
            "_eia_harm_twh",
            "_unsd_twh",
        ]
        print(f"=== {iso} ({sub['country_name'].iloc[0]}) — {args.year} ===")
        print(sub[cols].to_string(index=False))
    else:
        annual = sub.groupby("year", as_index=False)[
            ["value_reconciled", "uncertainty_low", "uncertainty_high", "_ember_twh", "_eia_harm_twh", "_unsd_twh"]
        ].sum()
        print(f"=== {iso} ({sub['country_name'].iloc[0]}) — annual totals (TWh) ===")
        print(annual.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
