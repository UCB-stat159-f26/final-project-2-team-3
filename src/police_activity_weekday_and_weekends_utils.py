from datetime import date

def weekday_or_weekend(date_str):
    
    date_obj = date.fromisoformat(date_str)
    
    # Extract the day of the week
    day_of_week_num = date_obj.weekday()

    if (day_of_week_num < 5):
        return 'weekday'
    return 'weekend'