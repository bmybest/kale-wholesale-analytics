# Where does a kale wholesaler make and lose money?

An end-to-end data analysis built on the real records of a small family kale wholesale business in Ratchaburi, Thailand
(Apr 2022 - Dec 2025). It turns messy exports into a clean dataset, finds where the margin is lost, tests the shop's own beliefs
(sales are higher before special days, the season and the weather matter), builds a daily demand forecast and an order-size rule,
and presents the results in a local Streamlit dashboard (`app.py`). The main sales and margin conclusions use eligible credit-sales rows only.

> **No data is published in this repository.** The data belongs to a real business. The repository contains the analysis code, the notebooks
> with their saved results (tables and charts), and the documentation, so the results can be read but not re-run
> (see [Privacy and ethics](#privacy-and-ethics)). The notebooks use a simulated copy of the data (names replaced by codes, money multiplied by one hidden constant).

## Business questions

1. Where does the margin per bag go: which channel, order size or customer pulls it down?
2. The shop says "sales are better before special days". Is that true, and how many days before?
3. Do the season or the weather (Kanchanaburi) change demand or price?
4. Can the next day's bags be forecast better than a simple rule, and how many bags should be prepared?

## Main findings

All numbers are from the simulated copy of the data. Shares and ratios are not changed by the hidden constant. Details and limits are in [`insights.md`](insights.md).

1. **Bangkok buys 23% of the bags but gives only 6% of the margin** (about 8-10 baht per bag, against 41-50 in Ratchaburi).
   One Bangkok customer takes about 20% of all bags at 8.1 baht per bag. Between 23% and 38% of Bangkok rows lose money each year (under 1.2% in Ratchaburi).
2. **Big orders and a few big customers have the lowest margin.** Orders of 20 bags or less give 51 baht per bag, orders above 300 bags give 32.
   7 of the 56 big Ratchaburi customers (10,000+ bags) are more than 8 baht per bag below the median.
3. **Only Chinese New Year shows a reliable "buy more before the holiday" effect**: the week before is about 25% above normal in each of 3 years, with a peak 3 days before.
   The other events do not repeat every year. Demand is higher in the rainy season in 3 of 4 years, but prices and margin follow no reliable season.
4. **Weather has little measured association.** In the notebook analysis, rainfall (same day and 7 days back) and temperature anomaly have negligible correlations with credit demand, buying price, selling price and gross margin (largest absolute correlation about 0.07). This does not establish that weather has no causal effect; the weather series is an estimate for one location.
5. **Daily demand is hard to forecast.** The best model is wrong by 18.0% of the bags (linear regression), against 19.1% for "same as yesterday".
   Special days, prices and the purchases of the day before add little. This is an honest negative result, tested on a separate year.
6. **A safety margin taken from the past forecast mistakes lowers the cost of wrong quantities by about 11%** compared with using the forecast alone.
   But the shop already buys within about 5% of what it sells, so the open question is whether the farm order is placed before or after the customers' orders are known.

## Data

The raw data is six exports from the shop's own records. The analysis conclusions below use usable credit-sales rows; cash sales are excluded because the daily summary has missing values and its cash revenue does not reconcile with the 2023 P&L. Neither raw nor simulated data should be published.

| Source                                             | Content                                                                          |
| -------------------------------------------------- | -------------------------------------------------------------------------------- |
| Daily profit table                                 | one row per day; the only source of cash revenue                                 |
| Credit sales, Ratchaburi / Nakhon Pathom / Bangkok | one row per order: date, customer, bags, price, total                            |
| Farm purchases                                     | daily blocks of bags and prices bought from the farm, with labels by destination |
| 2023 P&L (Jan-Jun)                                 | only the "other expenses" lines are used                                         |

After cleaning: 1,351 days (1 Apr 2022 - 11 Dec 2025), about 70,600 credit order rows used for margin (4.49 million bags) and 345 Ratchaburi credit customers.

**Simulated copy (kept private)**: names are replaced by codes (`C0001` customers, `S001` suppliers, `D001` destinations) and money is multiplied by one constant.
Because only one constant is used, ratios, shares, correlations, demand indexes and forecast errors in % are the same as with the real data.
The baht amounts are not real.

## Cleaning rules (the cleaning code is not published)

- Dates come in Buddhist and Gregorian years, and some have day and month swapped. They are repaired with a rule that keeps the dates in a plausible order.
- The farm file is a set of daily blocks. When a date appears more than once, the last block is kept.
- The main margin and demand findings use **credit sales only**. Cash sales are excluded because there is no reliable cash-sale ledger: the daily profit table conflicts with the 2023 P&L and has missing days.
- Subtotal rows are removed. Parts of the data that do not agree with each other are dropped, not guessed.
- Margin per bag = sales - (farm buying price of that destination on that day x bags). Nakhon Pathom and Bangkok totals are already net of transport.
- A credit row is used for margin only if it has a unit price, a farm buying price and a positive quantity, and lies inside the farm data period.
- Days where the Ratchaburi sales are missing are not used in the forecast (their total is too low to trust).

## Repository contents

```
app.py         Streamlit dashboard source (requires local data files)
notebooks/     05 margin analysis | 06 special days | 07 season and weather | 08 forecast | 09 order size  (outputs saved)
src/           07 special-day calendar | 08 weather download | 09 dashboard tables | 10 forecast table
insights.md    one-page summary of the findings and limits
```

The numbering starts at 05 because notebooks 00-04 and scripts 01-06 (reading and cleaning the raw files, making the simulated copy) are kept private.
There is no `data/` folder. The notebooks need data files that are not published, so **they cannot be re-run from this repository**; read the saved outputs instead.

| Notebook                   | Question                                       | Result                                                        |
| -------------------------- | ---------------------------------------------- | ------------------------------------------------------------- |
| `05_insights_margin`       | who and what pushes the margin per bag down?   | Bangkok, big orders, a few big customers                      |
| `06_event_effect`          | are sales higher before special days?          | only Chinese New Year, consistently                           |
| `07_season_weather`        | do season and weather change demand and price? | season: demand only; weather: negligible measured association |
| `08_forecast`              | can tomorrow's credit bags be forecast?        | 18.0% error vs 19.1% for "yesterday"                          |
| `09_order_size_newsvendor` | how many bags to prepare?                      | critical ratio 0.34, about 11% lower cost than forecast only  |

### Forecast results (test year 2025, 337 days)

Split by time: train until 31 Dec 2024, test 2025. WAPE = total absolute error / total bags (lower is better).

| Model                                     | MAE (bags per day) | WAPE      |
| ----------------------------------------- | ------------------ | --------- |
| same as yesterday (baseline)              | 659                | 19.1%     |
| average of last 7 days (baseline)         | 785                | 22.8%     |
| same weekday last week (baseline)         | 1,158              | 33.6%     |
| linear regression (weekday, season, lags) | **619**            | **18.0%** |
| random forest (same features)             | 643                | 18.7%     |

Adding Chinese New Year or all special days changes the error by at most 1 bag.

## How to read the results

Open the notebooks on GitHub: the tables and charts are saved in them, in this order: `05` to `09`.
The scripts in `src/` show how the special-day calendar, the weather download, the dashboard tables and the forecast table are made.
They need the private data files, so they are shown as code only. The weather script (`08_fetch_weather.py`) is the one part that runs alone (needs internet; weather data by Open-Meteo.com, CC BY 4.0).

## Streamlit dashboard

The Streamlit source in `app.py` provides five views: Executive Summary, Channel Performance, Customer Performance, Margin Improvement, and Seasonality & Events. Headline KPIs are totals for the selected years; the executive and channel views include calendar-year breakdowns. Customer and event analyses use the full study period.

The dashboard suppresses absolute monetary amounts and presents quantities, percentages, and normalized indices. The input files under `data/` are intentionally excluded from this repository, so the app requires the local project data to run and cannot be run from a public clone without those files.

A Power BI dashboard is also in progress and is not ready for release. The Power BI file is not included in this repository; example screenshots can be shared on request.

## Limits

- The data comes from one small business, and the forecast and rules are tested on one year only.
- Special days have only 3-4 occurrences each, so the effects are patterns, not proof.
- Margins are **gross margins**: labour, rent, salaries and other expenses are not deducted.
- The buying price is the price of the destination group on that day, not the exact cost of each bag.
- Cash sales are excluded from the main findings: the daily profit table shows about 10 times more cash revenue than the cash line of the 2023 P&L (26.2M vs 2.6M for Jan-Jun 2023), and some cash days are missing. The project therefore reports credit-sales results rather than treating the cash figures as reconciled.
- 23% of the days in 2022 and 13% in 2025 have no usable cash data. Credit orders without a unit price (74 rows) are dropped.
- Weather is one point (Kanchanaburi city) from a reanalysis source, not the farms' own measurements.
- A missing bag is assumed to be a lost sale and an extra bag is worth 0. If the shop can top up during the day, the best safety margin is higher.

## Privacy and ethics

- The data belongs to a real business, so **no data file is published**: not the real files, not the cleaned files, not the simulated copy. `.gitignore` blocks the `data/` folder and all CSV, JSON, Excel and Power BI files.
- The code that reads or cleans the raw files, and the notebooks that show real rows, are also kept private. Only an allow-list of scripts and notebooks can be published.
- The simulated copy keeps the real dates and bag quantities and hides names and money amounts. Notebook outputs show only this copy.
- The simulated files contain no Thai text, so a real name cannot be hidden in them.

## Tools

Python (pandas, numpy, scikit-learn, matplotlib, holidays, lunardate), Jupyter, Streamlit, Plotly.

## Data attribution

Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). Special-day dates are computed from the lunar calendar and the Thai public-holiday list.
Seasons follow the Thai Meteorological Department (hot 16 Feb - 15 May, rainy 16 May - 15 Oct, cool 16 Oct - 15 Feb).
