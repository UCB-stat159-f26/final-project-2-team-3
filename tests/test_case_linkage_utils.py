"""Test call-to-case matching and the denominators used in the summaries."""

import unittest

import pandas as pd

from src.case_linkage_utils import link_calls_to_cases, summarize_case_linkage


class CaseLinkageTests(unittest.TestCase):
    def test_links_exact_ids_without_multiplying_calls(self):
        calls = pd.DataFrame({
            "Incident_Number": ["2021-00000001", "2021-00000002", " 2021-00000003 "],
            "CreateDatetime": ["2021/05/01 12:00:00+00"] * 3,
            "Call_Type": ["Theft", "Traffic hazard", "Disturbance"],
        })
        # Two statute rows share an ID, and the same numeric suffix in a
        # different year must not match. The case occurrence year is irrelevant.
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
        # UTC timestamps straddle local midnight at both study-year boundaries.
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
        # Trailing whitespace must not hide a duplicate with a conflicting call type.
        calls = pd.DataFrame({
            "Incident_Number": ["2021-00000001", "2021-00000001 "],
            "CreateDatetime": ["2021/05/01 12:00:00+00"] * 2,
            "Call_Type": ["Theft", "Disturbance"],
        })
        cases = pd.DataFrame({"Case_Number": ["2021-00000001"]})

        with self.assertRaisesRegex(ValueError, "unique incident numbers"):
            link_calls_to_cases(calls, cases, 2021, 2021)


class CaseLinkageSummaryTests(unittest.TestCase):
    def setUp(self):
        # Only theft spans both years, so the fixture also covers a missing type-year pair.
        self.linked_calls = pd.DataFrame({
            "call_type": ["Theft"] * 4 + ["Traffic hazard"],
            "call_year": [2021, 2021, 2021, 2022, 2022],
            "has_matching_case": [True, False, False, True, False],
        })

    def test_pooled_share_uses_all_eligible_calls_and_keeps_zero_matches(self):
        # Unequal yearly volumes distinguish a pooled share from a mean of yearly shares.
        summary = summarize_case_linkage(self.linked_calls).set_index("call_type")

        self.assertEqual(summary.at["Theft", "total_calls"], 4)
        self.assertEqual(summary.at["Theft", "matched_calls"], 2)
        self.assertEqual(summary.at["Theft", "match_share"], 0.5)
        self.assertEqual(summary.at["Traffic hazard", "total_calls"], 1)
        self.assertEqual(summary.at["Traffic hazard", "matched_calls"], 0)
        self.assertEqual(summary.at["Traffic hazard", "match_share"], 0)

    def test_yearly_shares_use_counts_from_each_year(self):
        summary = summarize_case_linkage(self.linked_calls, by_year=True)
        summary = summary.set_index(["call_year", "call_type"])

        self.assertEqual(summary.at[(2021, "Theft"), "total_calls"], 3)
        self.assertEqual(summary.at[(2021, "Theft"), "matched_calls"], 1)
        self.assertAlmostEqual(summary.at[(2021, "Theft"), "match_share"], 1 / 3)
        self.assertEqual(summary.at[(2022, "Theft"), "match_share"], 1)
        # A year without calls of this type has no denominator for a case match share.
        self.assertNotIn((2021, "Traffic hazard"), summary.index)

    def test_empty_input_retains_summary_columns(self):
        # An empty study period should still produce the usual CSV headers.
        summary = summarize_case_linkage(self.linked_calls.iloc[:0], by_year=True)

        self.assertTrue(summary.empty)
        self.assertEqual(
            summary.columns.tolist(),
            ["call_year", "call_type", "total_calls", "matched_calls", "match_share"],
        )
