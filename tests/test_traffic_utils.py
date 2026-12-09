"""Tests for the five reusable notebook helpers (standard unittest library)."""

import sys
from pathlib import Path
import unittest

import pandas as pd
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.traffic_utils import (  # noqa: E402
    add_collision_coordinates,
    clean_collisions,
    clean_traffic_stops,
    filter_years,
    summarize_areas,
)


class TestYukaiUtils(unittest.TestCase):
    def test_filter_years_converts_dates_and_keeps_requested_years(self):
        source = pd.DataFrame({"Date": ["2023-12-31", "2024-01-01", "2025-12-31", "bad date"]})
        result = filter_years(source, "Date", 2024, 2025)
        self.assertEqual(len(result), 2)
        self.assertEqual(result["Date"].dt.year.tolist(), [2024, 2025])
        self.assertEqual(source["Date"].iloc[0], "2023-12-31")

    def test_clean_collisions_handles_missing_coordinates_and_duplicate_ids(self):
        source = pd.DataFrame({
            "Date": pd.to_datetime(["2024-02-01"] * 4),
            "ObjectId": [1, 1, 2, 3],
            "Accident Location": ["A", "A", "B", "C"],
            "x": [-13610000, -13610000, None, -13610001],
            "y": [4560000, 4560000, 4560001, 4560002],
        })
        result = clean_collisions(source)
        self.assertEqual(result["ObjectId"].tolist(), [1, 3])
        self.assertEqual(len(source), 4)

    def test_clean_traffic_stops_filters_and_counts_unique_stops(self):
        source = pd.DataFrame({
            "StopDate": pd.to_datetime(["2024-01-01"] * 6),
            "LEA_Record_ID": ["A", "A", "B", "C", "D", "E"],
            "City": ["BERKELEY", "BERKELEY", "OAKLAND", "BERKELEY", "BERKELEY", "BERKELEY"],
            "TypeOfStopDesc": ["Vehicular Stop", "Vehicular Stop", "Vehicular Stop", "Pedestrian Stop", "Vehicular Stop", "Vehicular Stop"],
            "TrafficViolationType": ["Moving violation"] * 5 + [None],
            "Latitude": [37.87, 37.87, 37.87, 37.87, None, 37.87],
            "Longitude": [-122.27] * 6,
        })
        result = clean_traffic_stops(source)
        self.assertEqual(result["LEA_Record_ID"].tolist(), ["A"])
        self.assertEqual(len(source), 6)

    def test_add_collision_coordinates_uses_expected_crs(self):
        forward = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
        x, y = forward.transform(-122.27, 37.87)
        source = pd.DataFrame({"x": [x], "y": [y]})
        result = add_collision_coordinates(source)
        self.assertAlmostEqual(result["Longitude"].iloc[0], -122.27, places=5)
        self.assertAlmostEqual(result["Latitude"].iloc[0], 37.87, places=5)
        self.assertEqual(source.columns.tolist(), ["x", "y"])

    def test_summarize_areas_includes_cells_present_in_only_one_dataset(self):
        collisions = pd.DataFrame({
            "Latitude": [37.8701, 37.8703, 37.8801],
            "Longitude": [-122.2701, -122.2703, -122.2801],
        })
        stops = pd.DataFrame({
            "Latitude": [37.8702, 37.8901],
            "Longitude": [-122.2702, -122.2901],
        })
        result = summarize_areas(collisions, stops)
        result = result.set_index(["area_lat", "area_lon"])
        self.assertEqual(result.loc[(37.87, -122.27), "Collisions"], 2)
        self.assertEqual(result.loc[(37.87, -122.27), "Traffic Stops"], 1)
        self.assertEqual(result.loc[(37.88, -122.28), "Traffic Stops"], 0)
        self.assertEqual(result.loc[(37.89, -122.29), "Collisions"], 0)


if __name__ == "__main__":
    unittest.main()
