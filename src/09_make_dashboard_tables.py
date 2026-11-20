"""
09_make_dashboard_tables.py
Make small, ready-to-use tables for the Power BI page "money leak" (same logic as notebook 05).
Reads the MOCK data by default, so the output can be shared.

Output (in --outdir)
  customer_margin.csv    1 row = 1 Ratchaburi credit customer: bags, price vs median, margin per bag, gap to the median
  order_size_margin.csv  margin per bag by order size
  channel_margin.csv     margin per bag, revenue and loss rows by channel and year

How to run
  python src/09_make_dashboard_tables.py --input data/mock/sales_rows_mock.csv --outdir data/powerbi
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

BIG_CUSTOMER_BAGS = 10000     # a "big" customer buys at least this many bags in total
LOW_MARGIN_GAP = 8            # "low margin" = more than 8 baht per bag below the median of the big customers


def load_usable_rows(path):
    """Credit sales rows that can be used for margin per bag (same rules as notebook 05)."""
    rows = pd.read_csv(path, parse_dates=["date"], low_memory=False)
    usable = ((~rows["has_oh_prik"]) & rows["in_farm_window"] & (rows["qty_kale"] > 0) & (rows["price"] > 0)
              & (rows["buy_price_source"] != "none") & (~rows["is_daily_cash_row"]))
    return rows[usable].copy()


def customer_table(x):
    rb = x[x["channel"] == "rb_credit"].copy()
    rb["rel_price"] = rb["price"] / rb.groupby("date")["price"].transform("median")   # price vs the median price of that day
    cust = rb.groupby("buyer_id").agg(bags=("qty_kale", "sum"), days_bought=("date", "nunique"),
                                      price_vs_median=("rel_price", "median"),
                                      total_margin=("margin", "sum")).reset_index()
    cust["margin_per_bag"] = cust["total_margin"] / cust["bags"]
    cust["is_big_customer"] = cust["bags"] >= BIG_CUSTOMER_BAGS
    median_margin = cust.loc[cust["is_big_customer"], "margin_per_bag"].median()
    cust["median_margin_big_customers"] = median_margin
    cust["is_low_margin"] = cust["is_big_customer"] & (cust["margin_per_bag"] < median_margin - LOW_MARGIN_GAP)
    cust["upside_to_median"] = np.where(cust["is_low_margin"], (median_margin - cust["margin_per_bag"]) * cust["bags"], 0.0)
    return cust.sort_values("margin_per_bag")


def order_size_table(x):
    rb = x[x["channel"] == "rb_credit"].copy()
    rb["order_size"] = pd.cut(rb["qty_kale"], [0, 20, 50, 100, 300, 1e9], labels=["<=20", "21-50", "51-100", "101-300", ">300"])
    t = rb.groupby("order_size", observed=True).agg(rows=("qty_kale", "size"), bags=("qty_kale", "sum"), total_margin=("margin", "sum")).reset_index()
    t["margin_per_bag"] = t["total_margin"] / t["bags"]
    t["sort_order"] = range(1, len(t) + 1)
    return t


def channel_table(x):
    x = x.assign(year=x["date"].dt.year, is_loss=x["margin"] < 0)
    t = x.groupby(["channel", "year"]).agg(rows=("qty_kale", "size"), bags=("qty_kale", "sum"), revenue=("total", "sum"),
                                           total_margin=("margin", "sum"), loss_rows=("is_loss", "sum")).reset_index()
    t["margin_per_bag"] = t["total_margin"] / t["bags"]
    t["loss_rows_pct"] = 100 * t["loss_rows"] / t["rows"]
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    x = load_usable_rows(a.input)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    cust, size, chan = customer_table(x), order_size_table(x), channel_table(x)
    cust.to_csv(out / "customer_margin.csv", index=False)
    size.to_csv(out / "order_size_margin.csv", index=False)
    chan.to_csv(out / "channel_margin.csv", index=False)
    print(f"usable rows: {len(x):,} | bags {x['qty_kale'].sum():,.0f} | margin per bag {x['margin'].sum() / x['qty_kale'].sum():.1f}")
    print(f"customers {len(cust)} | big {int(cust['is_big_customer'].sum())} | low margin {int(cust['is_low_margin'].sum())} "
          f"| upside to the median {cust['upside_to_median'].sum():,.0f}")


if __name__ == "__main__":
    main()
