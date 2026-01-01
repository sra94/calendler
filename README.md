# calendler
Calendler is a tool to convert multiple file nto calendar events.

## Scheduler to Calendar
This script extracts work shifts from a company PDF schedule and generates an iCalendar (`.ics`) file.  
The resulting `.ics` file can be imported into **Apple Calendar (iOS/macOS)**, **Google Calendar**, or **Outlook**.

### Features
- Reads shifts directly from the PDF (using `pdfplumber`).
- Automatically detects the **month and year** from the PDF (e.g., `set-25` → September 2025).
- Creates events for each work shift, skipping rest days split by `,` (configurable via `REST_DAY_PLACEHOLDER` environment variable e.g. `'PERMESSO, FERIE'` , default `'RIPOSO'`).
- Handles **overnight shifts** (e.g., `22:00 → 06:00`).
- Supports timezone localization (configurable via `TIMEZONE_LOCALIZATION` environment variable, default `Europe/Rome`).
- Outputs a `.ics` file named like `shifts_YYYY_MM.ics`.

### How to Use
```bash
REST_DAY_PLACEHOLDER="RIPOSO" TIMEZONE_LOCALIZATION="Europe/Rome" PDF_PATH="mypath/schedule.pdf" python scheduler_to_calendar.py
```

## Requirements
Python 3.8+ and the following dependencies:
```bash
pip install -r requirements.txt
```
