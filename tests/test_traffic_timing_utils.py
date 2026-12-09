import unittest

import pandas as pd

from src.traffic_timing_utils import (
    COLLISION_SERIES,
    compare_peak_hours,
    prepare_collisions,
    prepare_traffic_calls,
    summarize_hourly,
)


class TrafficTimingPreparationTests(unittest.TestCase):
    def test_calls_use_berkeley_date_and_exclude_unselected_records(self):
        # UTC timestamps straddle local New Year's midnight at both period boundaries.
        traffic_stop = "CFS T - Traffic Stop"
        calls = pd.DataFrame(
            [
                ("2021/01/01 07:59:00+00", traffic_stop, "BERKELEY", None),
                ("2021/01/01 08:00:00+00", traffic_stop, "BERKELEY", " "),
                ("2021/07/01 15:00:00+00", "CFS 1182 - Non Injury", "BERKELEY", None),
                ("2022/01/01 07:59:00+00", traffic_stop, "BERKELEY", None),
                ("2022/01/01 08:00:00+00", traffic_stop, "BERKELEY", None),
                ("2021/04/01 12:00:00+00", traffic_stop, "BERKELEY", "outside"),
                ("2021/04/01 12:00:00+00", traffic_stop, "OAKLAND", None),
                ("2021/04/01 12:00:00+00", "CFS 415 - Disturbance", "BERKELEY", None),
                ("invalid", traffic_stop, "BERKELEY", None),
            ],
            columns=["CreateDatetime", "Call_Type", "City", "NonBerkeley_Address"],
        )

        result = prepare_traffic_calls(calls, 2021, 2021)

        self.assertEqual(
            result["local_time"].tolist(),
            list(pd.to_datetime([
                "2021-01-01 00:00:00", "2021-07-01 08:00:00", "2021-12-31 23:59:00",
            ])),
        )
        self.assertEqual(
            result["series"].tolist(),
            ["Traffic stops", "Collision-related calls", "Traffic stops"],
        )

    def test_collisions_use_local_date_and_time(self):
        # Leave DateTime blank to ensure the local Date and Time fields drive selection.
        collisions = pd.DataFrame({
            "Date": ["2020-12-31", "2021-12-31", "2021-01-01", "2021-01-02"],
            "Time": ["23:59:00", "23:59:00", "00:00:00", None],
            "DateTime": [""] * 4,
        })

        result = prepare_collisions(collisions, 2021, 2021)

        self.assertEqual(
            result["local_time"].tolist(),
            list(pd.to_datetime(["2021-12-31 23:59:00", "2021-01-01 00:00:00"])),
        )
        self.assertEqual(result["series"].tolist(), ["Reported collisions"] * 2)


class HourlyComparisonTests(unittest.TestCase):
    def test_hourly_counts_include_zeros_and_normalize_by_series(self):
        # Different category totals expose accidental use of a shared denominator.
        events = pd.DataFrame({
            "local_time": pd.to_datetime([
                "2021-01-01 06:15:00", "2021-01-02 06:00:00",
                "2021-01-02 07:00:00", "2021-01-01 06:59:00", None,
            ]),
            "series": ["Traffic stops"] * 3 + [COLLISION_SERIES, "Missing time"],
        })

        hourly = summarize_hourly(events)
        stops = hourly.loc[hourly["series"].eq("Traffic stops")].set_index("hour")
        collisions = hourly.loc[hourly["series"].eq(COLLISION_SERIES)].set_index("hour")

        self.assertEqual(len(hourly), 48)
        self.assertEqual(stops.index.tolist(), list(range(24)))
        self.assertEqual(stops.at[0, "count"], 0)
        self.assertEqual(stops.at[0, "share"], 0)
        self.assertEqual(stops.at[6, "count"], 2)
        self.assertAlmostEqual(stops.at[6, "share"], 2 / 3)
        self.assertEqual(collisions.at[6, "share"], 1)
        self.assertAlmostEqual(stops["share"].sum(), 1)

    def test_peak_comparison_keeps_ties_and_uses_shortest_distance(self):
        # A stop peak at 23:00 is one hour from the collision peak at midnight.
        events = pd.DataFrame({
            "local_time": pd.to_datetime([
                "2021-01-01 00:15:00", "2021-01-01 12:15:00",
                "2021-01-01 17:30:00", "2021-01-01 23:30:00",
                "2021-01-01 12:30:00",
            ]),
            "series": [
                COLLISION_SERIES, COLLISION_SERIES, "Traffic stops",
                "Traffic stops", "Traffic hazards",
            ],
        })

        peaks = compare_peak_hours(summarize_hourly(events)).set_index("series")

        self.assertEqual(peaks.at[COLLISION_SERIES, "peak_hours"], (0, 12))
        self.assertEqual(peaks.at["Traffic stops", "peak_hours"], (17, 23))
        self.assertEqual(peaks.at["Traffic stops", "peak_count"], 1)
        self.assertEqual(peaks.at["Traffic stops", "peak_share"], 0.5)
        self.assertEqual(peaks.at["Traffic stops", "total_count"], 2)
        self.assertEqual(peaks.at["Traffic stops", "hours_from_collision_peak"], 1)
        self.assertEqual(peaks.at["Traffic hazards", "hours_from_collision_peak"], 0)

    def test_empty_input_has_no_hourly_rows_or_collision_peak(self):
        # Preserve the summary schema, but require a collision baseline to compare peaks.
        events = pd.DataFrame({
            "local_time": pd.to_datetime([]),
            "series": pd.Series(dtype=str),
        })

        hourly = summarize_hourly(events)

        self.assertTrue(hourly.empty)
        self.assertEqual(hourly.columns.tolist(), ["series", "hour", "count", "share"])
        with self.assertRaisesRegex(ValueError, "must include reported collisions"):
            compare_peak_hours(hourly)
