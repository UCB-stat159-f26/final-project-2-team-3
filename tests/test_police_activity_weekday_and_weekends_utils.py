from src.police_activity_weekday_and_weekends_utils import weekday_or_weekend()

def test_weekday_or_weekend_returns_correct_value():
	weekday_str = '2026-12-11'
	weekend_str = '2026-12-12'

	part_of_week_weekday = weekday_or_weekend(weekday_str)
	part_of_week_weekend = weekday_or_weekend(weekend_str)
	
	assert part_of_week_weekday == 'weekday'
	assert part_of_week_weekend == 'weekend'
