import json
import re
import sqlite3

import pandas as pd

from src.config import outputs_dir, panel_path, root_dir


def parse_queries(path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"--\s*name:\s*(\w+)\s*\n", text)
    return {parts[i].strip(): parts[i + 1].strip().rstrip(";") for i in range(1, len(parts), 2)}


def run_sql_checks() -> None:
    sql_path = root_dir / "sql" / "checks.sql"
    queries = parse_queries(sql_path)
    panel = pd.read_csv(panel_path)
    q7 = json.loads((outputs_dir / "q7_answers.json").read_text(encoding="utf-8"))

    with sqlite3.connect(":memory:") as conn:
        panel.to_sql("panel", conn, index=False, if_exists="replace")
        dups = pd.read_sql_query(queries["duplicate_keys"], conn)
        bounds = pd.read_sql_query(queries["bound_violations"], conn)
        narrow = pd.read_sql_query(queries["single_source_narrow_bands"], conn)
        top5 = pd.read_sql_query(queries["q7a_top5_sql"], conn)

    assert len(dups) == 0, f"duplicate keys found: {len(dups)}"
    assert len(bounds) == 0, f"uncertainty bound violations: {len(bounds)}"
    assert len(narrow) == 0, f"narrow single-source bands: {len(narrow)}"

    expected_top5 = [(d["iso3"], d["pp_change"]) for d in q7["q7a_solar_wind_growth_2015_2023"]["reconciled"][:5]]
    actual_top5 = list(zip(top5["country_iso3"], top5["pp_change"]))
    assert actual_top5 == expected_top5, f"sql mismatch vs python q7a: {actual_top5} != {expected_top5}"

    print("sqlite checks passed: 0 duplicate keys, 0 bound violations, 0 narrow single-source bands, q7a parity ok")


if __name__ == "__main__":
    run_sql_checks()
