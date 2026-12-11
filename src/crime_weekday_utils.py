"""Functions for comparing reported crime records by weekday and type."""
import pandas as pd

DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def occurrence_weekdays(dates):
    """Return local Berkeley weekdays for UTC occurrence timestamps.

    Args:
        dates (pd.Series): UTC timestamp strings from the case export.
    Returns:
        pd.Series: Weekday names in Pacific time; invalid dates are missing.
    """
    parsed = pd.to_datetime(dates, format='mixed', errors='coerce', utc=True)
    return parsed.dt.tz_convert('America/Los_Angeles').dt.day_name()


def weekday_counts(days, crime_types):
    """Tabulate valid record counts for each crime type and weekday.

    Args:
        days (pd.Series): Weekday names, indexed like crime_types.
        crime_types (pd.Series): Crime category labels.
    Returns:
        pd.DataFrame: Crime types as rows, Monday through Sunday as columns.
    """
    types = crime_types.astype('string').str.strip()
    valid = days.isin(DAYS) & types.notna() & ~types.str.lower().isin(
        ['', 'unknown', 'n/a', 'none', 'null', 'nan'])
    counts = pd.crosstab(types[valid], days[valid])
    return counts.reindex(columns=DAYS, fill_value=0)
