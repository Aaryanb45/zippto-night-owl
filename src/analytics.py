import json
import numpy as np
import pandas as pd
from scipy import stats
import duckdb

from .config import DB_FILE, QUALITY_FILE, COST_SHEET_FILE, RIDER_COST_FILE

def connect():
    return duckdb.connect(str(DB_FILE), read_only=True)

def load_orders():
    con = connect()
    try:
        return con.execute("SELECT * FROM clean_orders").df()
    finally:
        con.close()

def load_quality():
    with open(QUALITY_FILE, encoding="utf-8") as handle:
        return json.load(handle)

def build_answer_table(orders=None):
    if orders is None:
        orders = load_orders()
    launch = orders.loc[orders["since_launch"]].copy()
    delivered_total = int(len(orders))
    city = (launch.groupby("city", as_index=False)
            .agg(gmv=("gmv", "sum"), refunds=("refund_gmv", "sum"),
                 net_gmv=("net_gmv", "sum"), delivered_orders=("order_id", "count"))
            .sort_values("net_gmv", ascending=False))
    city["rank"] = range(1, len(city) + 1)

    night = launch.loc[launch["is_night"]]
    day = launch.loc[~launch["is_night"]]
    repeat_counts = night.groupby("customer_id").size()
    repeat_rate = float((repeat_counts >= 2).mean() * 100) if len(repeat_counts) else 0.0

    def refund_rate(frame):
        denominator = frame["gmv"].sum()
        return float(frame["refund_gmv"].sum() / denominator * 100) if denominator else 0.0

    margin = launch.groupby("is_night")["contribution_margin"].agg(["sum", "mean", "count"])
    margin_city = (night.groupby("city")["contribution_margin"].mean()
                   .sort_values())

    answers = [
        {"question": 1, "answer": f"{delivered_total:,} delivered orders",
         "method": "Unique order IDs; DELIVERED status; test orders excluded."},
        {"question": 2, "answer": "; ".join(
            f"{r.city} #{int(r['rank'])}: ₹{r.net_gmv:,.2f}" for _, r in city.iterrows()
        ), "method": "Delivered GMV less linked refund GMV, grouped by city since launch."},
        {"question": 3, "answer": f"{len(night) / len(launch) * 100:.2f}%",
         "method": "Night delivered orders (00:00–03:59 IST) / all delivered orders since launch."},
        {"question": 4, "answer": f"Night ₹{night.gmv.mean():,.2f}; Day ₹{day.gmv.mean():,.2f}",
         "method": "Mean delivered-order GMV since launch; refunds excluded from AOV."},
        {"question": 5, "answer": f"Night {night.is_ontime.mean() * 100:.2f}%; Day {day.is_ontime.mean() * 100:.2f}%",
         "method": "Delivered within promised_minutes / delivered orders, by order time band."},
        {"question": 6, "answer": f"Night ₹{margin.loc[True, 'mean']:,.2f}; Day ₹{margin.loc[False, 'mean']:,.2f}",
         "method": "Mean contribution margin after discount, linked refunds, rider, packaging and allocated night-store costs."},
        {"question": 7, "answer": f"{margin_city.index[0]} (₹{margin_city.iloc[0]:,.2f} per night order)",
         "method": "City with the lowest mean night contribution margin."},
        {"question": 8, "answer": f"{repeat_rate:.2f}%",
         "method": "Customers with 2+ night orders / customers with at least 1 night order since launch."},
        {"question": 9, "answer": f"Night {refund_rate(night):.2f}%; Day {refund_rate(day):.2f}%",
         "method": "Linked refunded GMV / delivered GMV, assigned to original order time band."},
        {"question": 10, "answer": f"{load_quality_value('duplicate_order_rows_removed'):,} rows",
         "method": "Excess rows after retaining one record per order_id."},
        {"question": 11, "answer": f"{load_quality_value('raw_utc_timestamp_rows'):,} rows",
         "method": "Raw created_at strings ending in Z, before deduplication."},
    ]

    con = connect()
    try:
        assignments = con.execute("SELECT * FROM experiment_assignment").df()
    finally:
        con.close()
    user_nights = night.groupby("customer_id").size()
    assignments["night_orders"] = assignments["customer_id"].map(user_nights).fillna(0).astype(int)
    group = assignments.groupby("experiment_group")["night_orders"].agg(["count", "sum", "mean"])
    treatment = assignments.loc[assignments["experiment_group"].eq("free_delivery"), "night_orders"].to_numpy()
    control = assignments.loc[assignments["experiment_group"].eq("control"), "night_orders"].to_numpy()
    lift = float(treatment.mean() / control.mean() - 1) if control.mean() else 0.0
    test = stats.ttest_ind(treatment, control, equal_var=False)
    rng = np.random.default_rng(2026)
    boot = []
    for _ in range(1200):
        ta = rng.choice(treatment, size=len(treatment), replace=True).mean()
        co = rng.choice(control, size=len(control), replace=True).mean()
        if co:
            boot.append(ta / co - 1)
    ci_low, ci_high = np.quantile(boot, [0.025, 0.975])
    answers.append({
        "question": 12,
        "answer": (
            f"Free delivery: {treatment.mean():.4f} night orders/assigned user "
            f"(n={len(treatment):,}); Control: {control.mean():.4f} "
            f"(n={len(control):,}); lift {lift * 100:.2f}% "
            f"(95% bootstrap CI {ci_low * 100:.2f}% to {ci_high * 100:.2f}%; "
            f"Welch p={test.pvalue:.3g})"
        ),
        "method": "All randomized assigned users included, including zero-night-order users; user is the unit of analysis."
    })
    return pd.DataFrame(answers), city, assignments, margin_city

def load_quality_value(key):
    return load_quality()[key]
