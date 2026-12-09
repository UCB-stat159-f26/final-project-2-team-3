import unittest

import pandas as pd

from src.case_linkage_utils import link_calls_to_cases


class CaseLinkageTests(unittest.TestCase):
    def test_links_exact_ids_without_multiplying_calls(self):
        calls = pd.DataFrame({
            "Incident_Number": ["2021-00000001", "2021-00000002", " 2021-00000003 "],
            "CreateDatetime": ["2021/05/01 12:00:00+00"] * 3,
            "Call_Type": ["Theft", "Traffic hazard", "Disturbance"],
        })
        cases = pd.DataFrame({
            "Case_Number": [
                "2021-00000001", "2021-00000001", "2020-00000002",
                "2021-00000003", None, "",
            ],
            "Occurred_Datetime": ["2020/12/31 19:00:00+00"] * 6,
        })

        linked = link_calls_to_cases(calls, cases, 2021, 2021)

        self.assertEqual(len(linked), 3)
        self.assertEqual(
            linked["incident_number"].tolist(),
            ["2021-00000001", "2021-00000002", "2021-00000003"],
        )
        self.assertEqual(linked["has_matching_case"].tolist(), [True, False, True])

    def test_filters_by_local_year_and_requires_usable_call_fields(self):
        calls = pd.DataFrame(
            [
                ("outside-before", "2021/01/01 07:59:00+00", "Theft"),
                ("start", "2021/01/01 08:00:00+00", "Theft"),
                ("end", "2022/01/01 07:59:00+00", "Traffic hazard"),
                ("outside-after", "2022/01/01 08:00:00+00", "Theft"),
                ("invalid-time", "invalid", "Theft"),
                (None, "2021/06/01 12:00:00+00", "Theft"),
                (" ", "2021/06/01 12:00:00+00", "Theft"),
                ("missing-type", "2021/06/01 12:00:00+00", None),
            ],
            columns=["Incident_Number", "CreateDatetime", "Call_Type"],
        )
        cases = pd.DataFrame({"Case_Number": ["start", None, ""]})

        linked = link_calls_to_cases(calls, cases, 2021, 2021)

        self.assertEqual(linked["incident_number"].tolist(), ["start", "end"])
        self.assertEqual(linked["call_year"].tolist(), [2021, 2021])
        self.assertEqual(linked["has_matching_case"].tolist(), [True, False])

    def test_rejects_duplicate_eligible_call_ids(self):
        calls = pd.DataFrame({
            "Incident_Number": ["2021-00000001", "2021-00000001 "],
            "CreateDatetime": ["2021/05/01 12:00:00+00"] * 2,
            "Call_Type": ["Theft", "Disturbance"],
        })
        cases = pd.DataFrame({"Case_Number": ["2021-00000001"]})

        with self.assertRaisesRegex(ValueError, "unique incident numbers"):
            link_calls_to_cases(calls, cases, 2021, 2021)
