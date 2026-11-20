"""
07_make_event_calendar.py
Build a calendar of special days (days when people meet, eat together or have a holiday).
Public information only, so the output can be shared.

Events (all years 2022-2026)
  chinese_new_year   lunar day 1 of month 1
  qingming           Qingming (Cheng Beng), 4 or 5 April
  songkran           13 April
  sart_chin          Chinese ghost festival, lunar day 15 of month 7
  moon_festival      Moon festival, lunar day 15 of month 8
  vegetarian_start   first day of the Vegetarian festival, lunar day 1 of month 9 (it lasts 9 days)
  new_year           1 January
  long_weekend       first day of any run of 3 or more days off in a row (weekends + Thai public holidays)

Output: data/reference/event_calendar.csv   (1 row = 1 event in 1 year)
  columns: event, year, event_date

How to run
  python src/07_make_event_calendar.py --outdir data/reference
Needs:  pip install holidays lunardate
"""
import argparse
from datetime import date, timedelta
from pathlib import Path

import holidays
import pandas as pd
from lunardate import LunarDate

YEARS = [2022, 2023, 2024, 2025, 2026]   # 2026 is included so the last days of the data have a 'next event'
QINGMING_DAY = {2022: 5, 2023: 5, 2024: 4, 2025: 4, 2026: 5}      # the day of April on which Qingming falls


def lunar(year, month, day):
    """Lunar date -> normal (Gregorian) date."""
    d = LunarDate(year, month, day).to_solar_date()
    return date(d.year, d.month, d.day)


def long_weekends(years):
    """First day of every run of 3+ days off (Saturday, Sunday or Thai public holiday)."""
    thai = holidays.Thailand(years=[years[0] - 1] + years + [years[-1] + 1])
    day, end = date(years[0], 1, 1), date(years[-1], 12, 31)
    off = {}
    while day <= end + timedelta(days=7):
        off[day] = day.weekday() >= 5 or day in thai
        day += timedelta(days=1)
    result, run_start, run_len = [], None, 0
    for d in sorted(off):
        if off[d]:
            run_start, run_len = (d, 1) if run_len == 0 else (run_start, run_len + 1)
        else:
            if run_len >= 3 and run_start.year in years:
                result.append(run_start)
            run_len = 0
    return result


def main(outdir):
    rows = []
    for y in YEARS:
        rows += [("chinese_new_year", y, lunar(y, 1, 1)),
                 ("qingming", y, date(y, 4, QINGMING_DAY[y])),
                 ("songkran", y, date(y, 4, 13)),
                 ("sart_chin", y, lunar(y, 7, 15)),
                 ("moon_festival", y, lunar(y, 8, 15)),
                 ("vegetarian_start", y, lunar(y, 9, 1)),
                 ("new_year", y, date(y, 1, 1))]
    rows += [("long_weekend", d.year, d) for d in long_weekends(YEARS)]
    cal = pd.DataFrame(rows, columns=["event", "year", "event_date"]).sort_values("event_date")
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    cal.to_csv(out / "event_calendar.csv", index=False)
    print(cal[cal["event"] != "long_weekend"].to_string(index=False))
    print(f"\nlong weekends: {(cal['event'] == 'long_weekend').sum()}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", required=True)
    main(ap.parse_args().outdir)
