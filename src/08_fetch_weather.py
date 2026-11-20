"""
08_fetch_weather.py
Download daily weather history for Kanchanaburi from Open-Meteo (free, no account, no key).

Run this on YOUR computer (it needs internet access):
  python src/08_fetch_weather.py --outdir data/reference

Output: data/reference/weather_kanchanaburi.csv
  date, temp_mean, temp_max, temp_min (degrees C), rain_mm (total rain of the day), rain_hours (hours with rain)

Notes
  * The numbers are a model estimate for a grid cell of about 10 km around the point (reanalysis data),
    not a measurement of one weather station. Good for rain / temperature patterns, not for exact amounts.
  * Data: Open-Meteo.com, licence CC BY 4.0. Write "Weather data by Open-Meteo.com" in the case study.
  * Point used: Kanchanaburi city (14.0228 N, 99.5328 E). Change --lat / --lon to use another place.
"""
import argparse
import csv
import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

URL = "https://archive-api.open-meteo.com/v1/archive"
DAILY = ["temperature_2m_mean", "temperature_2m_max", "temperature_2m_min", "precipitation_sum", "precipitation_hours"]
COLUMNS = ["date", "temp_mean", "temp_max", "temp_min", "rain_mm", "rain_hours"]


def build_url(lat, lon, start, end):
    query = dict(latitude=lat, longitude=lon, start_date=start, end_date=end,
                 daily=",".join(DAILY), timezone="Asia/Bangkok")
    return URL + "?" + urllib.parse.urlencode(query)


def parse_response(text):
    """JSON text from Open-Meteo -> list of rows (one per day)."""
    daily = json.loads(text)["daily"]
    return [[daily["time"][i]] + [daily[name][i] for name in DAILY] for i in range(len(daily["time"]))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--lat", type=float, default=14.0228)
    ap.add_argument("--lon", type=float, default=99.5328)
    ap.add_argument("--start", default="2022-03-01")      # a month before the farm data starts (for lagged rain)
    ap.add_argument("--end", default="2025-12-31")
    a = ap.parse_args()

    url = build_url(a.lat, a.lon, a.start, a.end)
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            rows = parse_response(response.read().decode("utf-8"))
    except urllib.error.URLError as error:
        raise SystemExit(f"Could not download the weather data ({error}).\n"
                         f"Open this address in a browser to check it works:\n{url}")

    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "weather_kanchanaburi.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        writer.writerows(rows)
    missing = sum(1 for r in rows if any(v is None for v in r[1:]))
    print(f"saved {len(rows):,} days ({rows[0][0]} to {rows[-1][0]}) to {path}; days with a missing value: {missing}")


if __name__ == "__main__":
    main()
