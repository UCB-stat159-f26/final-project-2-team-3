"""Unit tests for the second STAT 159 research-question helper module."""

import unittest

import pandas as pd

from src.yukai_force_utils import (
    filter_by_year,
    normalize_block_address,
    clean_service_calls,
    clean_force_incidents,
    summarize_blocks,
)


class TestYukaiForceUtils(unittest.TestCase):
    def test_filter_by_year(self):
        data = pd.DataFrame({"date": ["2023-12-31", "2024-06-01", "2025-10-01", "bad"]})
        cleaned = filter_by_year(data, "date", 2024, 2025)
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(data.loc[0, "date"], "2023-12-31")

    def test_filter_by_year_local_timezone(self):
        data = pd.DataFrame({"date": [
            "2024/01/01 01:00:00+00",  # Previous day (2023) in Berkeley
            "2024/01/01 20:00:00+00",  # 2024 in Berkeley
        ]})
        cleaned = filter_by_year(
            data, "date", 2024, 2025, timezone="America/Los_Angeles"
        )
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned.iloc[0]["date"].year, 2024)

    def test_normalize_block_address(self):
        self.assertEqual(normalize_block_address("2100 Block of Shattuck"), "2100 SHATTUCK")
        self.assertEqual(normalize_block_address("2100 SHATTUCK AVE"), "2100 SHATTUCK")
        self.assertEqual(
            normalize_block_address("2100 Block of Martin Luther King Jr"),
            normalize_block_address("2100 MARTIN LUTHER KING JR WAY"),
        )
        self.assertTrue(pd.isna(normalize_block_address("Shattuck Ave & Center St")))
        self.assertTrue(pd.isna(normalize_block_address(None)))

    def test_clean_service_calls(self):
        sample = pd.DataFrame({
            "Incident_Number": ["a", "a", "b", "c"],
            "CreateDatetime": pd.to_datetime(["2024-01-01"] * 4),
            "Block_Address": ["2100 SHATTUCK AVE", "2100 SHATTUCK AVE",
                              "Bancroft & Telegraph", "2100 SHATTUCK AVE"],
            "City": ["BERKELEY", "BERKELEY", "BERKELEY", "OAKLAND"],
            "Call_Type": ["CFS 415"] * 4,
            "Source": ["Telephone"] * 4,
        })
        result = clean_service_calls(sample)
        self.assertEqual(len(result), 2)
        self.assertEqual(result.loc[result.Incident_Number.eq("a"), "block"].iloc[0],
                         "2100 SHATTUCK")
        self.assertEqual(len(sample), 4)

    def test_clean_force_incidents(self):
        sample = pd.DataFrame({
            "Incident Number": [1, 1, 2, 3],
            "OccurredDate": pd.to_datetime(["2024-02-01"] * 4),
            "Block Address": ["2100 Block of Shattuck"] * 4,
            "City": ["Berkeley", "Berkeley", "Berkeley", "Oakland"],
        })
        result = clean_force_incidents(sample)
        self.assertEqual(len(result), 2)
        self.assertEqual(result.loc[result["Incident Number"].eq(1), "block"].iloc[0],
                         "2100 SHATTUCK")
        self.assertEqual(len(sample), 4)

    def test_summarize_blocks(self):
        calls = pd.DataFrame({"block": ["100 MAIN", "100 MAIN", "200 MAIN", pd.NA]})
        force = pd.DataFrame({"block": ["100 MAIN", "300 MAIN", pd.NA]})
        result = summarize_blocks(calls, force).set_index("block")
        self.assertEqual(result.loc["100 MAIN", "Calls"], 2)
        self.assertEqual(result.loc["100 MAIN", "Force Incidents"], 1)
        self.assertEqual(result.loc["100 MAIN", "Incidents per 1000 Calls"], 500)
        self.assertEqual(result.loc["200 MAIN", "Force Incidents"], 0)
        self.assertNotIn("300 MAIN", result.index)


if __name__ == "__main__":
    unittest.main()
