"""Prepare Berkeley traffic records for an hourly comparison."""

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
