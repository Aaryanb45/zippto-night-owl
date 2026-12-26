import json
import re
from pathlib import Path

import pandas as pd

from .config import (
    ASSIGNMENTS_FILE, CLEAN_ORDERS_FILE, COST_SHEET_FILE, CUSTOMERS_FILE,
    DB_FILE, LAUNCH_DATE, ORDERS_FILE, PROCESSED_DIR, QUALITY_FILE,
    RIDER_COST_FILE, RIDERS_FILE, STORES_FILE,
)

CITY_MAP = {
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
}

def parse_timestamp_to_ist(value):
    """Z-suffixed timestamps are UTC; naive timestamps are already IST."""
    ts = pd.Timestamp(value)
    if ts.tzinfo is not None:
        return ts.tz_convert("Asia/Kolkata").tz_localize(None)
    return ts

def normalize_city(series):
    normalized = series.astype("string").str.strip().str.lower().map(CITY_MAP)
    if normalized.isna().any():
        unknown = sorted(series[normalized.isna()].dropna().astype(str).unique().tolist())
        raise ValueError(f"Unmapped city values found: {unknown}")
    return normalized

def run_pipeline():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(ORDERS_FILE)
    raw_rows = len(raw)
    utc_rows = int(raw["created_at"].astype(str).str.endswith("Z").sum())
    duplicate_rows = int(raw.duplicated("order_id", keep="first").sum())
    duplicate_ids = int(raw["order_id"].duplicated().sum())

    raw["created_at_ist"] = raw["created_at"].map(parse_timestamp_to_ist)
    raw["city"] = normalize_city(raw["city"])
    raw["source_priority"] = raw["source_system"].eq("app").astype(int)

    # For replicated order IDs, prefer the app record; both records describe
    # the same business event and UTC/IST versions resolve to the same instant.
    orders = (raw.sort_values(["source_priority"])
                  .drop_duplicates("order_id", keep="last")
                  .drop(columns=["source_priority"])
                  .copy())

    customers = pd.read_csv(CUSTOMERS_FILE)
    stores = pd.read_csv(STORES_FILE)
    riders = pd.read_csv(RIDERS_FILE)
    assignments = pd.read_csv(ASSIGNMENTS_FILE)
    rider_costs = pd.read_csv(RIDER_COST_FILE)
    with open(COST_SHEET_FILE, encoding="utf-8") as handle:
        cost_sheet = json.load(handle)

    for frame in (customers, stores, riders):
        frame["city"] = normalize_city(frame["city"])

    # Refund rows have a synthetic -R suffix and are mapped back to their
    # original order. Refund GMV is stored as a positive magnitude here.
    refunds = orders.loc[orders["status"].eq("REFUNDED") & ~orders["is_test"]].copy()
    refunds["base_order_id"] = refunds["order_id"].str.replace(r"-R$", "", regex=True)
    refund_map = refunds.groupby("base_order_id")["gmv"].sum().abs()

    delivered = orders.loc[
        orders["status"].eq("DELIVERED") & ~orders["is_test"]
    ].copy()
    delivered["refund_gmv"] = delivered["order_id"].map(refund_map).fillna(0.0)
    delivered["net_gmv"] = delivered["gmv"] - delivered["refund_gmv"]
    delivered["hour_ist"] = delivered["created_at_ist"].dt.hour
    delivered["order_date_ist"] = delivered["created_at_ist"].dt.date
    delivered["is_night"] = delivered["hour_ist"].between(0, 3)
    delivered["since_launch"] = (
        delivered["created_at_ist"] >= pd.Timestamp(LAUNCH_DATE)
    )
    delivered["is_ontime"] = (
        delivered["delivered_minutes"].notna()
        & (delivered["delivered_minutes"] <= delivered["promised_minutes"])
    )

    delivered = delivered.merge(
        rider_costs, left_on="hour_ist", right_on="hour", how="left",
        validate="many_to_one"
    ).drop(columns=["hour"])
    delivered = delivered.rename(columns={"rider_cost_per_order": "rider_cost"})
    delivered["packaging_cost"] = float(cost_sheet["packaging_cost_per_order"])
    delivered["gross_margin_rate"] = float(cost_sheet["gross_margin_on_goods"])
    delivered["net_revenue"] = (
        delivered["gross_margin_rate"] * (
            delivered["gmv"] - delivered["discount"] - delivered["refund_gmv"]
        ) + delivered["delivery_fee"]
    )
    delivered["variable_cost"] = (
        delivered["rider_cost"] + delivered["packaging_cost"]
    )
    delivered["cm_before_store_cost"] = (
        delivered["net_revenue"] - delivered["variable_cost"]
    )

    # Allocate every night-enabled store-night cost, including zero-order
    # store-nights, across all night orders in that city over the analysis window.
    launch_orders = delivered.loc[delivered["since_launch"]].copy()
    launch_end = launch_orders["created_at_ist"].max().normalize()
    launch_days = len(pd.date_range(pd.Timestamp(LAUNCH_DATE), launch_end, freq="D"))
    night_stores = stores.loc[stores["night_enabled"]]
    store_nights_by_city = night_stores.groupby("city").size() * launch_days
    store_cost_per_city = (
        store_nights_by_city * float(cost_sheet["night_store_cost_per_store_per_night_inr"])
    )
    night_orders_by_city = launch_orders.loc[launch_orders["is_night"]].groupby("city").size()
    allocation = (store_cost_per_city / night_orders_by_city).replace(
        [float("inf"), -float("inf")], 0
    ).fillna(0)
    launch_orders["night_store_cost_per_order"] = 0.0
    night_mask = launch_orders["is_night"]
    launch_orders.loc[night_mask, "night_store_cost_per_order"] = (
        launch_orders.loc[night_mask, "city"].map(allocation).fillna(0.0)
    )
    launch_orders["contribution_margin"] = (
        launch_orders["cm_before_store_cost"]
        - launch_orders["night_store_cost_per_order"]
    )
    # Preserve full delivered history and attach store-cost allocation only to launch rows.
    delivered["night_store_cost_per_order"] = 0.0
    delivered["contribution_margin"] = delivered["cm_before_store_cost"]
    delivered = delivered.drop(columns=["contribution_margin", "night_store_cost_per_order"])
    delivered = delivered.merge(
        launch_orders[["order_id", "night_store_cost_per_order", "contribution_margin"]],
        on="order_id", how="left", validate="one_to_one"
    )
    delivered["night_store_cost_per_order"] = delivered["night_store_cost_per_order"].fillna(0.0)
    delivered["contribution_margin"] = delivered["contribution_margin"].fillna(
        delivered["cm_before_store_cost"]
    )

    # Persist the analytical model.
    delivered.to_parquet(CLEAN_ORDERS_FILE, index=False)
    import duckdb
    con = duckdb.connect(str(DB_FILE))
    con.register("raw_orders_df", raw.drop(columns=["created_at_ist", "city", "source_priority"], errors="ignore"))
    con.register("clean_orders_df", delivered)
    con.register("customers_df", customers)
    con.register("stores_df", stores)
    con.register("riders_df", riders)
    con.register("assignments_df", assignments)
    con.execute("CREATE OR REPLACE TABLE raw_orders AS SELECT * FROM raw_orders_df")
    con.execute("CREATE OR REPLACE TABLE clean_orders AS SELECT * FROM clean_orders_df")
    con.execute("CREATE OR REPLACE TABLE customers AS SELECT * FROM customers_df")
    con.execute("CREATE OR REPLACE TABLE stores AS SELECT * FROM stores_df")
    con.execute("CREATE OR REPLACE TABLE riders AS SELECT * FROM riders_df")
    con.execute("CREATE OR REPLACE TABLE experiment_assignment AS SELECT * FROM assignments_df")
    con.close()

    quality = {
        "raw_order_rows": raw_rows,
        "unique_order_ids": int(raw["order_id"].nunique()),
        "duplicate_order_rows_removed": duplicate_rows,
        "duplicate_order_ids": duplicate_ids,
        "raw_utc_timestamp_rows": utc_rows,
        "test_order_rows_excluded": int(orders["is_test"].sum()),
        "cancelled_rows_excluded": int(orders["status"].eq("CANCELLED").sum()),
        "refund_rows": int(len(refunds)),
        "delivered_orders_after_cleaning": int(len(delivered)),
        "unmapped_city_values": 0,
        "launch_start_ist": LAUNCH_DATE,
        "launch_end_ist": str(launch_end.date()),
        "launch_calendar_days": launch_days,
        "night_enabled_stores": int(len(night_stores)),
        "night_store_nights_included": int(len(night_stores) * launch_days),
        "unmatched_refund_rows": int((~refunds["base_order_id"].isin(delivered["order_id"])).sum()),
        "cleaning_policy": [
            "UTC timestamps ending in Z converted to Asia/Kolkata; naive timestamps treated as IST.",
            "Duplicate order IDs deduplicated, preferring app rows.",
            "City spellings normalized to four canonical cities.",
            "Test orders, cancelled orders and non-delivered orders excluded from delivered-order KPIs.",
            "Refund rows linked to original order IDs using the -R suffix and subtracted from GMV.",
            "Night store cost includes every night-enabled store-night, including zero-order nights."
        ],
    }
    with open(QUALITY_FILE, "w", encoding="utf-8") as handle:
        json.dump(quality, handle, indent=2)
    return quality

if __name__ == "__main__":
    print(json.dumps(run_pipeline(), indent=2))
