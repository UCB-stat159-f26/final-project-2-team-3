import unittest

import pandas as pd

from src.traffic_timing_utils import prepare_collisions, prepare_traffic_calls


class TrafficTimingPreparationTests(unittest.TestCase):
    def test_calls_use_berkeley_date_and_exclude_unselected_records(self):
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
