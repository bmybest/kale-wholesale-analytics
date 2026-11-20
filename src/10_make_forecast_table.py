"""
10_make_forecast_table.py
Make one table for forecasting the daily number of bags sold on credit.
1 row = 1 day. The target is "bags" and the other columns are features that are known before the day starts.

Features
  weekday              0 = Monday ... 6 = Sunday
  month                1 - 12
  season               hot / rainy / cool (Thai Meteorological Department seasons)
  cny_pre_week         1 if the day is 1-7 days before Chinese New Year (the only event with a proven effect, see notebook 06)
  event_pre_week_any   1 if the day is in the week before ANY event of the calendar (only for testing, not proven)
  lag_1                bags sold yesterday
  lag_7                bags sold 7 days ago (same weekday last week)
  mean_prev_7          average bags of the last 7 days (yesterday and the 6 days before)

Other columns
  set                  "train" for dates up to 2024-12-31, "test" for 2025 (split by time, never random)

Days that are not trusted
  If the Ratchaburi credit sales are missing on a day (Ratchaburi is about 65% of all bags), the total of that day is too low.
  We do not use the bags of such a day at all: the day is removed, and so are the days whose lag features
  would use it (the next day, the next 7 days for the 7-day average, and the same weekday next week).

Input  : data/mock/daily_master_mock.csv  (quantities and dates are the same as in the real data)
         data/reference/event_calendar.csv, data/reference/daily_event_features.csv
Output : data/forecast/daily_forecast_table.csv

How to run
  python src/10_make_forecast_table.py
"""
import argparse
from pathlib import Path

import pandas as pd

LAST_TRAIN_DATE = "2024-12-31"   # everything after this date is the test set
PRE_WEEK_DAYS = 7                # "before the event" = the 7 days before it


def get_season(date):
    """Thai seasons: hot 16 Feb - 15 May, rainy 16 May - 15 Oct, cool 16 Oct - 15 Feb."""
    md = date.month * 100 + date.day          # example: 16 May -> 516
    if 216 <= md <= 515:
        return "hot"
    if 516 <= md <= 1015:
        return "rainy"
    return "cool"


def load_daily_bags(path):
    """Read the daily master table and keep only the credit bags per day."""
    daily = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
    # Ratchaburi is about 65% of all bags. If it is missing, the total for that day is not reliable,
    # so we set the bags of that day to "missing" (NaN). The lags below then become missing too.
    table = pd.DataFrame({"bags": daily["qty_credit_total"].where(daily["qty_rb_credit"].notna())})
    return table


def check_one_row_per_day(table):
    """Lags use "shift", so every calendar day must be in the table exactly once."""
    all_days = pd.date_range(table.index.min(), table.index.max())
    if len(all_days) != len(table) or not table.index.equals(all_days):
        raise SystemExit("The table has missing or repeated days. Fix this before making lag features.")


def add_calendar_features(table):
    table["weekday"] = table.index.dayofweek
    table["month"] = table.index.month
    table["season"] = [get_season(d) for d in table.index]
    return table


def add_event_features(table, calendar_path, event_features_path):
    # Chinese New Year: 1 if one of the next 7 days is Chinese New Year
    calendar = pd.read_csv(calendar_path, parse_dates=["event_date"])
    cny_dates = set(calendar.loc[calendar["event"] == "chinese_new_year", "event_date"])
    flags = []
    for day in table.index:
        next_days = [day + pd.Timedelta(days=k) for k in range(1, PRE_WEEK_DAYS + 1)]
        flags.append(int(any(d in cny_dates for d in next_days)))
    table["cny_pre_week"] = flags

    # Any event: this column was already made by script 07
    events = pd.read_csv(event_features_path, parse_dates=["date"]).set_index("date")
    table["event_pre_week_any"] = events["in_pre_week"].reindex(table.index).astype(int)
    return table


def add_lag_features(table):
    table["lag_1"] = table["bags"].shift(1)
    table["lag_7"] = table["bags"].shift(7)
    # shift(1) first, so that today's value is NOT inside the average
    table["mean_prev_7"] = table["bags"].shift(1).rolling(7).mean()
    return table


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/mock/daily_master_mock.csv")
    parser.add_argument("--calendar", default="data/reference/event_calendar.csv")
    parser.add_argument("--event_features", default="data/reference/daily_event_features.csv")
    parser.add_argument("--outdir", default="data/forecast")
    args = parser.parse_args()

    table = load_daily_bags(args.input)
    check_one_row_per_day(table)
    table = add_calendar_features(table)
    table = add_event_features(table, args.calendar, args.event_features)
    table = add_lag_features(table)

    # Remove the days that cannot be used: the first 7 days (no lag values yet) and the days that depend on a missing day
    not_trusted = table.index[table["bags"].isna()]
    before = len(table)
    table = table.dropna(subset=["bags", "lag_1", "lag_7", "mean_prev_7"])
    print(f"days not trusted (Ratchaburi missing): {[str(d.date()) for d in not_trusted]}")
    print(f"dropped {before - len(table)} rows in total (first 7 days + not trusted days + days that use them in a lag)")

    table["set"] = ["train" if d <= pd.Timestamp(LAST_TRAIN_DATE) else "test" for d in table.index]

    columns = ["bags", "weekday", "month", "season", "cny_pre_week", "event_pre_week_any",
               "lag_1", "lag_7", "mean_prev_7", "set"]
    table = table[columns].reset_index()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    table.to_csv(outdir / "daily_forecast_table.csv", index=False)

    print(f"rows {len(table)} | {table['date'].min().date()} to {table['date'].max().date()}")
    print(table["set"].value_counts().to_string())
    print("Chinese New Year pre-week days per year:")
    print(table[table["cny_pre_week"] == 1].groupby(table["date"].dt.year).size().to_string())
    print(f"saved daily_forecast_table.csv in the folder '{outdir.name}'")


if __name__ == "__main__":
    main()
