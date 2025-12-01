import datetime

def add_weekdays(start_date, workdays_to_add):
    current_date = start_date
    added_days = 0
    while workdays_to_add > 0:
        current_date += datetime.timedelta(days=1)
        if current_date.weekday() < 5:  # Monday–Friday
            workdays_to_add -= 1
        added_days += 1
    return current_date, added_days
