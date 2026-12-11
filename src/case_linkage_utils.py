"""Link Berkeley police calls to case records and summarize the matches."""

import pandas as pd


def link_calls_to_cases(
    calls: pd.DataFrame, cases: pd.DataFrame, start_year: int, end_year: int
) -> pd.DataFrame:
    """Return one row per eligible call with an indicator for a matching case.

    calls contains the raw text columns Incident_Number, CreateDatetime, and
    Call_Type. cases contains the raw Case_Number column from the case export.
    start_year and end_year are inclusive Berkeley-local call creation years.
    Calls with unusable timestamps, IDs, or types are excluded. Duplicate
    eligible call IDs raise ValueError because the unit of analysis is the call.

    The returned columns are incident_number (text), call_type (text),
    call_year (integer), and has_matching_case (boolean). A match means that
    the call ID appears in the case export after trimming whitespace. The case
    occurrence date does not restrict the match.
    """
    # Convert to local time before selecting years so New Year's Eve stays in
    # the year in which the call was logged in Berkeley.
    call_year = (
        pd.to_datetime(
            calls["CreateDatetime"],
            format="%Y/%m/%d %H:%M:%S%z",
            errors="coerce",
            utc=True,
        )
        .dt.tz_convert("America/Los_Angeles")
        .dt.year
    )
    incident_number = calls["Incident_Number"].astype("string").str.strip()
    call_type = calls["Call_Type"].astype("string").str.strip()
    eligible = (
        call_year.between(start_year, end_year)
        & incident_number.fillna("").ne("")
        & call_type.fillna("").ne("")
    )
    linked = pd.DataFrame({
        "incident_number": incident_number.loc[eligible],
        "call_type": call_type.loc[eligible],
        "call_year": call_year.loc[eligible].astype(int),
    })
    # A duplicated call ID can have conflicting types, so fail before counting it.
    if linked["incident_number"].duplicated().any():
        raise ValueError("Eligible calls must have unique incident numbers.")

    # A case can have multiple statute rows. Checking ID membership preserves
    # one row per call, even if the same case number appears more than once.
    case_numbers = cases["Case_Number"].astype("string").str.strip().dropna().unique()
    return linked.assign(has_matching_case=linked["incident_number"].isin(case_numbers))


def summarize_case_linkage(
    linked_calls: pd.DataFrame, *, by_year: bool = False
) -> pd.DataFrame:
    """Return matching case counts and proportions by call type.

    linked_calls is the one-row-per-call result of link_calls_to_cases.
    by_year groups call types separately within each Berkeley-local call year
    when True. The result contains call_type, total_calls, matched_calls, and
    match_share (a proportion from 0 to 1), preceded by call_year when grouped
    by year. Every observed call type is included, even with zero matches.
    """
    groups = ["call_year", "call_type"] if by_year else ["call_type"]
    counts = linked_calls.groupby(groups, observed=True, as_index=False).agg(
        total_calls=("has_matching_case", "size"),
        matched_calls=("has_matching_case", "sum"),
    )
    # The denominator includes both matched and unmatched eligible calls.
    return counts.assign(match_share=counts["matched_calls"] / counts["total_calls"])
