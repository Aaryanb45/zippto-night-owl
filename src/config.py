from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
ORDERS_FILE = RAW_DIR / "orders.csv"
CUSTOMERS_FILE = RAW_DIR / "customers.csv"
STORES_FILE = RAW_DIR / "stores.csv"
RIDERS_FILE = RAW_DIR / "riders.csv"
ASSIGNMENTS_FILE = RAW_DIR / "experiment_assignment.csv"
COST_SHEET_FILE = RAW_DIR / "cost_sheet.json"
RIDER_COST_FILE = RAW_DIR / "cost_rider_by_hour.csv"
DB_FILE = PROCESSED_DIR / "zippto.duckdb"
CLEAN_ORDERS_FILE = PROCESSED_DIR / "cleaned_orders.parquet"
QUALITY_FILE = PROCESSED_DIR / "data_quality.json"
LAUNCH_DATE = "2026-09-28"
