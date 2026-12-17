from pathlib import Path
import unittest
import pandas as pd

root = Path(__file__).resolve().parent.parent
panel_path = root / "panel.csv"


class TestPanel(unittest.TestCase):
    def test_panel_schema_and_shape(self):
        df = pd.read_csv(panel_path)
        expected_cols = [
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
        self.assertEqual(list(df.columns), expected_cols)
        self.assertEqual(len(df), 20 * 15 * 7)
        self.assertEqual(df["country_iso3"].nunique(), 20)
        self.assertTrue({"IND", "USA", "DEU", "CHN", "BRA", "ZAF"}.issubset(set(df["country_iso3"])))
        self.assertEqual(set(df["source_type"]), {"coal", "gas", "hydro", "nuclear", "wind", "solar", "other"})
        self.assertEqual(int(df["year"].min()), 2010)
        self.assertEqual(int(df["year"].max()), 2024)

    def test_uncertainty_bounds_and_single_source_rules(self):
        df = pd.read_csv(panel_path)
        self.assertFalse(df[["value_reconciled", "uncertainty_low", "uncertainty_high"]].isna().any().any())
        self.assertTrue((df["uncertainty_low"] >= 0).all())
        self.assertTrue((df["uncertainty_low"] <= df["value_reconciled"] + 1e-9).all())
        self.assertTrue((df["value_reconciled"] <= df["uncertainty_high"] + 1e-9).all())
        self.assertTrue(df["n_independent_sources"].isin([1, 2, 3]).all())

        single_nonzero = df[(df["n_independent_sources"] == 1) & (df["value_reconciled"] > 0)]
        self.assertGreater(len(single_nonzero), 0)
        rel_width = (single_nonzero["uncertainty_high"] - single_nonzero["uncertainty_low"]) / single_nonzero["value_reconciled"]
        # single-source non-zero rows must carry wider bands (>= 24% total width) and an explicit flag
        self.assertTrue((rel_width >= 0.239).all())
        self.assertTrue(single_nonzero["flag"].str.contains("single").all())

    def test_outputs_and_diagrams_exist(self):
        self.assertTrue((root / "outputs" / "discrepancy_ranked.csv").exists())
        self.assertTrue((root / "outputs" / "transformation_log.csv").exists())
        self.assertTrue((root / "outputs" / "reconciliation_diagnostics.csv").exists())
        self.assertTrue((root / "outputs" / "yoy_shocks.csv").exists())
        self.assertTrue((root / "outputs" / "bonus_per_capita_check.csv").exists())
        self.assertTrue((root / "outputs" / "q7_answers.json").exists())
        self.assertTrue((root / "outputs" / "fig_discrepancy_and_q7.png").exists())
        self.assertTrue((root / "docs" / "source_lineage.png").exists())
        self.assertTrue((root / "data" / "raw" / "manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
