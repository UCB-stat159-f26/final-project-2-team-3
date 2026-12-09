"""Prepare and compare Berkeley traffic records by local hour."""

import pandas as pd


TRAFFIC_CALL_TYPES = {
    "CFS T - Traffic Stop": "Traffic stops",
    "CFS PRKVIO - Parking Violation": "Parking violations",
    "CFS TRFHAZ - Traffic Hazard": "Traffic hazards",
    "CFS 23103 - Reckless Vehicle": "Reckless driving",
    "CFS 1180 - Major Injuries": "Collision-related calls",
    "CFS 1181 - Minor Injuries": "Collision-related calls",
    "CFS 1182 - Non Injury": "Collision-related calls",
    "CFS 1183 - Unknown Injuries": "Collision-related calls",
    "CFS 20001 - Hit & Run Injuries": "Collision-related calls",
    "CFS 20002 - Hit & Run Prop.": "Collision-related calls",
}
COLLISION_SERIES = "Reported collisions"


def prepare_traffic_calls(
    calls: pd.DataFrame, start_year: int, end_year: int
) -> pd.DataFrame:
    """Keep selected traffic calls in Berkeley during the inclusive year range.

    calls contains raw Call_Type, CreateDatetime, City, and NonBerkeley_Address
    columns. The return value contains local_time (Berkeley wall-clock datetime)
    and series (traffic call category), with one row per qualifying input row.
    Rows with unknown timestamps, unselected codes, or out-of-city locations
    are excluded. UTC timestamps are converted before filtering by year.
    """
    local_time = (
        pd.to_datetime(
            calls["CreateDatetime"], format="%Y/%m/%d %H:%M:%S%z",
            errors="coerce", utc=True,
        )
        .dt.tz_convert("America/Los_Angeles")
        .dt.tz_localize(None)
    )
    series = calls["Call_Type"].map(TRAFFIC_CALL_TYPES)
    # City is BERKELEY even on some calls flagged with a non-Berkeley address.
    in_berkeley = calls["City"].eq("BERKELEY") & (
        calls["NonBerkeley_Address"].fillna("").str.strip().eq("")
    )
    included = (
        in_berkeley & series.notna()
        & local_time.dt.year.between(start_year, end_year)
    )
    return pd.DataFrame({"local_time": local_time, "series": series}).loc[included]


def prepare_collisions(
    collisions: pd.DataFrame, start_year: int, end_year: int
) -> pd.DataFrame:
    """Keep dated collisions during the inclusive range of Berkeley local years.

    collisions contains raw Date and Time columns in local time. The return
    value contains local_time (Berkeley wall-clock datetime) and series
    (the reported-collision label), with one row per qualifying input row.
    Rows whose local date or time cannot be parsed are excluded.
    """
    # The export's DateTime field uses a different clock from Date and Time.
    local_time = pd.to_datetime(
        collisions["Date"] + " " + collisions["Time"],
        format="%Y-%m-%d %H:%M:%S", errors="coerce",
    )
    included = local_time.dt.year.between(start_year, end_year)
    return pd.DataFrame({
        "local_time": local_time.loc[included],
        "series": COLLISION_SERIES,
    })


def summarize_hourly(events: pd.DataFrame) -> pd.DataFrame:
    """Return counts and within-series shares for all 24 local hours.

    events contains local_time (Berkeley wall-clock datetime) and series
    (call category or reported collisions). Rows with either value missing
    are excluded. The result has series, hour (0–23), count, and share
    (a proportion from 0 to 1). Each observed series includes zero-count hours.
    """
    valid_events = events.dropna(subset=["local_time", "series"])
    counts = (
        valid_events.assign(hour=valid_events["local_time"].dt.hour)
        .groupby(["series", "hour"], observed=True)
        .size()
    )
    # Include hours with no recorded events so each series spans the full day.
    series_and_hour = pd.MultiIndex.from_product(
        [valid_events["series"].unique(), range(24)], names=["series", "hour"]
    )
    hourly = counts.reindex(series_and_hour, fill_value=0).rename("count").reset_index()
    totals = hourly.groupby("series", observed=True)["count"].transform("sum")
    return hourly.assign(share=hourly["count"] / totals)


def compare_peak_hours(hourly: pd.DataFrame) -> pd.DataFrame:
    """Compare the busiest local hours for each series with reported collisions.

    hourly is the dataframe from summarize_hourly and must include reported
    collisions. The result has one row per series with its total count,
    all tied peak hours as a sorted tuple, the count and share at each peak,
    and the shortest distance in hours to any collision peak. The distance
    treats midnight as adjacent to 11 p.m.
    """
    if not hourly["series"].eq(COLLISION_SERIES).any():
        raise ValueError("Hourly counts must include reported collisions.")

    grouped_counts = hourly.groupby("series", sort=False, observed=True)["count"]
    # Compare every hour to its series maximum so ties are preserved.
    peak_rows = hourly.loc[hourly["count"].eq(grouped_counts.transform("max"))]
    peaks = peak_rows.groupby("series", sort=False, observed=True).agg(
        peak_hours=("hour", lambda hours: tuple(sorted(hours))),
        peak_count=("count", "first"),
        peak_share=("share", "first"),
    )
    peaks["total_count"] = grouped_counts.sum()
    collision_peaks = peaks.at[COLLISION_SERIES, "peak_hours"]

    def closest_peak_distance(hours: tuple[int, ...]) -> int:
        gaps = (abs(hour - collision) for hour in hours for collision in collision_peaks)
        # Check the direct gap and the gap across midnight for each pair of peaks.
        return min(min(gap, 24 - gap) for gap in gaps)

    peaks["hours_from_collision_peak"] = peaks["peak_hours"].map(closest_peak_distance)
    return peaks.reset_index()
