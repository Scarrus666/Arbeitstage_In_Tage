# OLD CODE - SIMPLE BASH OUTPUT
import datetime
 
# Startdatum: 9. September 2025 (Dienstag)
start_date = datetime.date(2025, 9, 9)
 
# Funktion, um die Arbeitstage zu zählen
def add_weekdays(start_date, workdays_to_add):
    current_date = start_date
    added_days = 0
    while workdays_to_add > 0:
        current_date += datetime.timedelta(days=1)
        # Wenn der Tag ein Wochentag ist (Mo-Fr), erhöhen wir die Zähler für Arbeitstage
        if current_date.weekday() < 5:
            workdays_to_add -= 1
        added_days += 1
    return current_date, added_days
 
# Berechnungen für 30 bis 45 Arbeitstage
end_date_30, days_30 = add_weekdays(start_date, 30)
end_date_45, days_45 = add_weekdays(start_date, 45)
 
print(f"Enddatum für 30 Arbeitstage: {end_date_30}, Kalendertage: {days_30}")
print(f"Enddatum für 45 Arbeitstage: {end_date_45}, Kalendertage: {days_45}")
