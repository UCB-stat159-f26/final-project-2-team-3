"""Data preparation for Berkeley police activity and use-of-force analysis.

This module uses only pandas and Python's standard library. It operates on
DataFrames and never modifies or saves the original CSV files.
"""

import re

import pandas as pd


_STREET_SUFFIXES = (
    "AVE", "AVENUE", "ST", "STREET", "WAY", "BLVD", "BOULEVARD",
    "RD", "ROAD", "DR", "DRIVE", "CT", "COURT", "PL", "PLACE",
    "LN", "LANE", "TER", "TERRACE", "PKWY", "PARKWAY", "CIR",
    "CIRCLE", "HWY", "HIGHWAY",
)


def filter_by_year(data: pd.DataFrame, date_column: str,
                   start_year: int = 2024, end_year: int = 2025,
                   timezone: str | None = None) -> pd.DataFrame:
    """Keep records from a specified inclusive calendar-year range.

    Parameters
    ----------
    data : pandas.DataFrame
        Original table containing a date column.
    date_column : str
        Column containing dates or datetimes.
    start_year, end_year : int
        First and last calendar years to retain, inclusive.
    timezone : str or None, default None
        When given, parse date-times as UTC and convert them to this local
        timezone before filtering (e.g., ``America/Los_Angeles`` for calls
        for service). Without a timezone, parse as local/naive dates.

    Returns
    -------
    pandas.DataFrame
        Filtered copy, with ``date_column`` parsed to timezone-naive local
        datetime values. Invalid dates are omitted. Input is not changed.
    """
    result = data.copy()
    if timezone is not None:
        dates = pd.to_datetime(result[date_column], errors="coerce", utc=True)
        dates = dates.dt.tz_convert(timezone).dt.tz_localize(None)
    else:
        dates = pd.to_datetime(result[date_column], errors="coerce")
    result[date_column] = dates
    return result[dates.dt.year.between(start_year, end_year)].copy()


def normalize_block_address(address: object) -> object:
    """Convert a street-block address to a common comparison key.

    Parameters
    ----------
    address : object
        Address text, such as ``'2100 Block of Shattuck'`` or
        ``'2100 SHATTUCK AVE'``. Missing values are allowed.

    Returns
    -------
    str or pandas.NA
        Uppercase block-number + street-name key (``'2100 SHATTUCK'``),
        or ``pandas.NA`` when an address lacks a leading street number.
        Intersections and unnumbered locations are excluded, not geocoded.

    Notes
    -----
    These are approximate street blocks rather than verified identical
    addresses. Street abbreviations and spelled-out ordinal numbers may
    still prevent matches. Check coverage before interpreting results.
    """
    if pd.isna(address):
        return pd.NA
    text = str(address).strip().upper()
    text = re.sub(r"[^A-Z0-9 ]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    match = re.fullmatch(r"(\d+)\s+(?:BLOCK\s+OF\s+)?(.+)", text)
    if not match:
        return pd.NA
    number, street = match.groups()
    suffixes = "|".join(_STREET_SUFFIXES)
    street = re.sub(r"\s+(?:" + suffixes + r")$", "", street).strip()
    return f"{number} {street}" if street else pd.NA


def clean_service_calls(data: pd.DataFrame) -> pd.DataFrame:
    """Prepare unique Berkeley calls-for-service records for spatial counts.

    Parameters
    ----------
    data : pandas.DataFrame
        Year-filtered records with ``Incident_Number``, ``CreateDatetime``,
        ``Block_Address``, ``City``, ``Call_Type``, and ``Source`` columns.

    Returns
    -------
    pandas.DataFrame
        Berkeley calls, one per nonmissing incident ID, with ``block``
        comparison key appended. Rows with unmatchable addresses remain
        available so location coverage can be reported. Input unchanged.
    """
    columns = ["Incident_Number", "CreateDatetime", "Block_Address",
               "City", "Call_Type", "Source"]
    result = data.loc[
        data["City"].astype("string").str.strip().str.upper().eq("BERKELEY"),
        columns,
    ].copy()
    result = result.dropna(subset=["Incident_Number", "CreateDatetime"])
    result = result.drop_duplicates(subset="Incident_Number")
    result["block"] = result["Block_Address"].map(normalize_block_address)
    return result


def clean_force_incidents(data: pd.DataFrame) -> pd.DataFrame:
    """Prepare Berkeley use-of-force records as distinct incidents.

    Parameters
    ----------
    data : pandas.DataFrame
        Year-filtered use-of-force table with ``Incident Number``,
        ``OccurredDate``, ``Block Address``, and ``City`` columns.

    Returns
    -------
    pandas.DataFrame
        One record per nonmissing ``Incident Number`` for Berkeley,
        with ``block`` comparison key appended. Missing/unmatchable blocks
        are retained to report their coverage. Input is not modified.

    Notes
    -----
    The raw file has multiple rows for some incidents because individual
    uses of force, officers, or subjects are recorded separately. Counting
    raw rows would overstate the number of unique incidents.
    """
    columns = ["Incident Number", "OccurredDate", "Block Address", "City"]
    result = data.loc[
        data["City"].astype("string").str.strip().str.upper().eq("BERKELEY"),
        columns,
    ].copy()
    result = result.dropna(subset=["Incident Number", "OccurredDate"])
    result = result.drop_duplicates(subset="Incident Number")
    result["block"] = result["Block Address"].map(normalize_block_address)
    return result


def summarize_blocks(calls: pd.DataFrame,
                     force: pd.DataFrame) -> pd.DataFrame:
    """Compare logged calls and distinct force incidents by street block.

    Parameters
    ----------
    calls : pandas.DataFrame
        Output of ``clean_service_calls`` with normalized ``block`` values.
    force : pandas.DataFrame
        Output of ``clean_force_incidents`` with normalized ``block`` values.

    Returns
    -------
    pandas.DataFrame
        One row per usable call-address block, with ``block``, ``Calls``,
        ``Force Incidents``, and ``Incidents per 1000 Calls``. Blocks with
        calls but no matching force incident have zero force count. Force
        addresses lacking a matching call block are excluded from this
        comparison, not assumed to have zero calls.

    Notes
    -----
    The ratio is descriptive, not the probability that a particular call
    led to a use-of-force incident; the datasets are not event-level joined.
    """
    call_counts = calls.dropna(subset=["block"]).groupby("block").size()
    force_counts = force.dropna(subset=["block"]).groupby("block").size()

    result = call_counts.rename("Calls").to_frame().join(
        force_counts.rename("Force Incidents"), how="left"
    ).fillna({"Force Incidents": 0})
    result[["Calls", "Force Incidents"]] = result[
        ["Calls", "Force Incidents"]
    ].astype(int)
    result["Incidents per 1000 Calls"] = (
        1000 * result["Force Incidents"] / result["Calls"]
    )
    return result.reset_index()
