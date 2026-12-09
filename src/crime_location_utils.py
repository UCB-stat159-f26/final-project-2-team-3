"""Functions for comparing reported crime records across geographic areas."""
import pandas as pd


def clean_locations(data, column):
    """Return a Series of nonmissing, stripped geographic labels.

    Args:
        data (pd.DataFrame): Crime records.
        column (str): Column containing a geographic area, such as a beat.
    Returns:
        pd.Series: Valid area labels, preserving the original row index.
    """
    labels = data[column].astype('string').str.strip()
    missing = labels.str.lower().isin(['', 'unknown', 'n/a', 'none', 'null', 'nan'])
    return labels[labels.notna() & ~missing]


def location_counts(locations):
    """Count records per area and compute percentages among valid records.

    Args:
        locations (pd.Series): Cleaned geographic labels.
    Returns:
        pd.DataFrame: Area, count and percent, sorted by descending count.
    """
    counts = locations.value_counts().rename_axis('location').reset_index(name='count')
    counts['percent'] = 100 * counts['count'] / counts['count'].sum()
    return counts
