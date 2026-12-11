import pandas as pd
from src.crime_weekday_utils import occurrence_weekdays, weekday_counts, DAYS


def test_occurrence_weekdays():
    dates = pd.Series(['2025-01-06 12:00:00+00', '2025-01-13 03:00:00+00', 'invalid', None])
    days = occurrence_weekdays(dates)
    assert days.iloc[:2].tolist() == ['Monday', 'Sunday']
    assert days.iloc[2:].isna().all()


def test_weekday_counts():
    days = pd.Series(['Monday', 'Monday', 'Sunday', None, 'Friday'])
    types = pd.Series(['Theft', 'Theft', 'Assault', 'Theft', 'Unknown'])
    counts = weekday_counts(days, types)
    assert counts.columns.tolist() == DAYS
    assert counts.loc['Theft', 'Monday'] == 2
    assert counts.loc['Assault', 'Sunday'] == 1
    assert counts.to_numpy().sum() == 3


def test_empty_counts():
    counts = weekday_counts(pd.Series([None]), pd.Series(['Unknown']))
    assert counts.empty
    assert counts.columns.tolist() == DAYS
