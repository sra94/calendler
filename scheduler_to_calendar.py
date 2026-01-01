import os
import re
from datetime import datetime, timedelta

import pdfplumber
import pytz
from ics import Calendar, Event

DEFAULT_CALENDAR_NAME = "calendar.ics"

MONTHS_IT = {
    "gen": 1, "feb": 2, "mar": 3, "apr": 4,
    "mag": 5, "giu": 6, "lug": 7, "ago": 8,
    "set": 9, "ott": 10, "nov": 11, "dic": 12,
}


def _extract_year_month(text: str):
    # Look for patterns like "set-25" or "ott-24"
    m = re.search(r"\b([a-z]{3})-(\d{2})\b", text.lower())
    if not m:
        now = datetime.now()
        month = now.month
        year = now.year
        print(f"No month/year found, defaulting to current month/year: {month:02d}/{year}")
        return year, month

    month_str, year_str = m.group(1), m.group(2)
    month = MONTHS_IT.get(month_str)
    year = 2000 + int(year_str)  # e.g. "25" -> 2025
    print(f"Detected month/year: {month:02d}/{year}")
    return year, month


def _pdf_to_calendar(pdf_path, output_ics=DEFAULT_CALENDAR_NAME):
    calendar = Calendar()

    with pdfplumber.open(pdf_path) as pdf:
        full_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        year, month = _extract_year_month(full_text)
        if output_ics == DEFAULT_CALENDAR_NAME:
            output_ics = f"shifts_{year}_{month:02d}.ics"

        # Retrieve rest day
        rest_days_env = os.environ.get("REST_DAY_PLACEHOLDER", "RIPOSO")
        rest_days = [day.strip() for day in rest_days_env.replace(",", " ").split() if day.strip()]

        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue

            for line in text.splitlines():
                parts = line.strip().split()

                # Valid rows start with the day number
                if not parts or not parts[0].isdigit():
                    continue

                day = int(parts[0])

                if any(day in line.upper() for day in rest_days):
                    continue  # skip rest days

                try:
                    start_str, end_str = parts[2], parts[3]
                    location = " ".join(parts[4:-1])
                except Exception:
                    continue

                # Parse time
                start_time = datetime.strptime(start_str, "%H:%M").time()
                end_time = datetime.strptime(end_str, "%H:%M").time()

                rome = pytz.timezone(os.environ.get("TIMEZONE_LOCALIZATION", "Europe/Rome"))
                start_dt = rome.localize(datetime(year, month, day, start_time.hour, start_time.minute))
                end_dt = rome.localize(datetime(year, month, day, end_time.hour, end_time.minute))

                # If the end time is after midnight -> next day
                if end_dt <= start_dt:
                    end_dt += timedelta(days=1)

                print("Add shift:", start_dt, end_dt, location)

                e = Event()
                e.name = "Work shift"
                e.begin = start_dt
                e.location = location
                e.end = end_dt
                calendar.events.add(e)

    with open(output_ics, "w") as f:
        f.writelines(calendar)

    print(f"Calendar saved to {output_ics}")

if __name__ == "__main__":
    _pdf_to_calendar(os.environ.get("PDF_PATH"))
