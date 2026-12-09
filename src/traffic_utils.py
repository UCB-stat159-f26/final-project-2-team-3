"""Reusable preparation and geographic summary functions for STAT 159 Project 3.

Functions work with BPD collision and stop data for the notebook
``notebooks/yukai_collisions_vs_traffic_stops.ipynb``.
"""

import pandas as pd
from pyproj import Transformer


def filter_years(data: pd.DataFrame, date_column: str,
                 start_year: int, end_year: int) -> pd.DataFrame:
    """Keep records with dates between two calendar years, inclusive.

    Parameters
    ----------
    data : pandas.DataFrame
        Original records containing ``date_column``.
    date_column : str
        Name of the column containing dates as strings or datetimes.
    start_year : int
        First year to include.
    end_year : int
        Last year to include, inclusive.

    Returns
    -------
    pandas.DataFrame
        A filtered copy with ``date_column`` converted to datetime.
        Missing or invalid dates are excluded. ``data`` is not modified.
    """
    result = data.copy()
    result[date_column] = pd.to_datetime(result[date_column], errors="coerce")
    return result[
        result[date_column].dt.year.between(start_year, end_year)
    ].copy()


def clean_collisions(data: pd.DataFrame) -> pd.DataFrame:
    """Keep the collision fields needed for spatial analysis and unique events.

    Parameters
    ----------
    data : pandas.DataFrame
        Collision records with ``Date``, ``ObjectId``, ``Accident Location``,
        ``x``, and ``y`` columns, after the study-year filter.

    Returns
    -------
    pandas.DataFrame
        A copy with those five columns, valid projected coordinates, and
        one row per nonmissing ``ObjectId``. The first row is kept when an
        identifier repeats. Original data is unchanged.
    """
    result = data[["Date", "ObjectId", "Accident Location", "x", "y"]].copy()
    result["x"] = pd.to_numeric(result["x"], errors="coerce")
    result["y"] = pd.to_numeric(result["y"], errors="coerce")
    result = result.dropna(subset=["Date", "ObjectId", "x", "y"])
    return result.drop_duplicates(subset="ObjectId").copy()


def clean_traffic_stops(data: pd.DataFrame) -> pd.DataFrame:
    """Select and deduplicate Berkeley vehicular traffic-violation stops.

    Parameters
    ----------
    data : pandas.DataFrame
        Police-stop records containing ``StopDate``, ``LEA_Record_ID``,
        ``City``, ``TypeOfStopDesc``, ``TrafficViolationType``, ``Latitude``,
        and ``Longitude``, after the study-year filter.

    Returns
    -------
    pandas.DataFrame
        A copy with five columns: ``StopDate``, ``LEA_Record_ID``,
        ``TrafficViolationType``, ``Latitude``, and ``Longitude``. Only
        Berkeley vehicular stops with a nonmissing traffic violation and
        valid coordinates are kept. Repeated stop IDs count once (first
        remaining row). The input is not modified.
    """
    selected = data[
        data["City"].astype("string").str.strip().str.upper().eq("BERKELEY")
        & data["TypeOfStopDesc"].eq("Vehicular Stop")
        & data["TrafficViolationType"].notna()
    ].copy()

    selected = selected[
        ["StopDate", "LEA_Record_ID", "TrafficViolationType", "Latitude", "Longitude"]
    ].copy()
    selected["Latitude"] = pd.to_numeric(selected["Latitude"], errors="coerce")
    selected["Longitude"] = pd.to_numeric(selected["Longitude"], errors="coerce")
    selected = selected.dropna(
        subset=["StopDate", "LEA_Record_ID", "Latitude", "Longitude"]
    )
    return selected.drop_duplicates(subset="LEA_Record_ID").copy()


def add_collision_coordinates(data: pd.DataFrame) -> pd.DataFrame:
    """Convert collision coordinates from Web Mercator to latitude/longitude.

    Parameters
    ----------
    data : pandas.DataFrame
        Collision records with numeric ``x`` and ``y`` coordinates in
        EPSG:3857 (Web Mercator).

    Returns
    -------
    pandas.DataFrame
        A copy containing additional ``Longitude`` and ``Latitude`` columns
        in EPSG:4326 (WGS84). Original columns remain and input is unchanged.
    """
    result = data.copy()
    transformer = Transformer.from_crs("EPSG:3857", "EPSG:4326", always_xy=True)
    result["Longitude"], result["Latitude"] = transformer.transform(
        result["x"].to_numpy(), result["y"].to_numpy()
    )
    return result


def summarize_areas(collisions: pd.DataFrame, stops: pd.DataFrame,
                    decimals: int = 2) -> pd.DataFrame:
    """Compare incident counts in approximately sized geographic cells.

    Parameters
    ----------
    collisions : pandas.DataFrame
        Cleaned collision events with ``Latitude`` and ``Longitude``.
    stops : pandas.DataFrame
        Cleaned unique traffic stops with ``Latitude`` and ``Longitude``.
    decimals : int, default 2
        Decimal places for rounding latitude and longitude into cells.
        Two decimal places represents approximately 1-km-scale areas;
        these are not official city neighborhood boundaries.

    Returns
    -------
    pandas.DataFrame
        One row per occupied cell, with ``area_lat``, ``area_lon``,
        ``Collisions``, and ``Traffic Stops`` columns. Counts are integers,
        and cells with only one incident type have zero for the other.
        Neither input DataFrame is modified.
    """
    collision_cells = collisions.assign(
        area_lat=collisions["Latitude"].round(decimals),
        area_lon=collisions["Longitude"].round(decimals),
    )
    stop_cells = stops.assign(
        area_lat=stops["Latitude"].round(decimals),
        area_lon=stops["Longitude"].round(decimals),
    )

    collision_counts = collision_cells.groupby(["area_lat", "area_lon"]).size()
    stop_counts = stop_cells.groupby(["area_lat", "area_lon"]).size()

    return pd.DataFrame({
        "Collisions": collision_counts,
        "Traffic Stops": stop_counts,
    }).fillna(0).astype(int).reset_index()
