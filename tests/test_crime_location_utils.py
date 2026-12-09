import pandas as pd
import pytest
from src.crime_location_utils import clean_locations, location_counts


def test_clean_locations():
    data = pd.DataFrame({'beat': [' A ', 'B', None, '', 'Unknown', 'A']})
    assert clean_locations(data, 'beat').tolist() == ['A', 'B', 'A']


def test_location_counts():
    result = location_counts(pd.Series(['A', 'A', 'B']))
    assert result['location'].tolist() == ['A', 'B']
    assert result['count'].tolist() == [2, 1]
    assert result['percent'].sum() == pytest.approx(100)
    assert result.loc[0, 'percent'] == pytest.approx(200 / 3)


def test_empty_locations():
    assert location_counts(pd.Series([], dtype='string')).empty
