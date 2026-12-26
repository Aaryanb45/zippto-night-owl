# Internal API and data contract

## Architecture decision

The challenge asks for a SQL/notebook repository, a live dashboard and a report. It does not require a separately hosted REST API or multi-user transactional backend. The implementation therefore uses a modular Python service layer and local DuckDB database rather than adding an unnecessary HTTP service.

## Module interfaces

### `src.cleaning`
- `parse_timestamp_to_ist(value) -> pandas.Timestamp`: converts timezone-aware/UTC values to IST; treats naive values as IST.
- `normalize_city(series) -> pandas.Series`: maps known city aliases to canonical names and raises an error for unknown values.
- `run_pipeline() -> dict`: loads raw inputs, validates/cleans, builds derived metrics, persists Parquet and DuckDB tables, and returns a quality audit.

### `src.analytics`
- `connect() -> duckdb.DuckDBPyConnection`: opens the local analytical database read-only.
- `load_orders() -> pandas.DataFrame`: returns the cleaned delivered-order fact table.
- `load_quality() -> dict`: returns the pipeline audit.
- `build_answer_table(orders=None) -> tuple`: returns the 12-answer table, city GMV summary, experiment assignment outcomes and city margin summary.

## DuckDB tables

| Table | Grain | Purpose |
|---|---|---|
| `raw_orders` | Raw source row | Audit and raw-row quality checks |
| `clean_orders` | One delivered order ID | KPI and unit-economics analysis |
| `customers` | One customer | Customer dimension |
| `stores` | One store | Store and night-enabled dimension |
| `riders` | One rider | Rider dimension |
| `experiment_assignment` | One assigned customer | Randomized experiment denominator |

## Data contract: `clean_orders`

Important fields:
- `order_id`: unique delivered order identifier.
- `customer_id`, `store_id`, `rider_id`: source entity identifiers.
- `city`: canonical city name.
- `created_at_ist`: timezone-normalized order timestamp.
- `hour_ist`, `order_date_ist`: time dimensions.
- `is_night`: true for 00:00–03:59 IST.
- `since_launch`: true on/after 2026-09-28 00:00 IST.
- `gmv`, `discount`, `delivery_fee`: order economics inputs.
- `refund_gmv`, `net_gmv`: linked refund and net GMV.
- `rider_cost`, `packaging_cost`, `night_store_cost_per_order`: cost components.
- `net_revenue`, `contribution_margin`: calculated economics.
- `is_ontime`: delivered minutes <= promised minutes.

## SQL interface

The executable SQL for all 12 business questions is in `sql/answers.sql`. Run the pipeline first to create `data/processed/zippto_night_owl.duckdb` (actual configured filename: `zippto.duckdb`).

## Error handling

- Unknown city aliases fail the pipeline instead of being silently assigned.
- Missing raw input files raise file I/O errors with the source path.
- The dashboard displays a load error and points the operator to the pipeline command.
- DuckDB connections are opened read-only by the analytics layer and closed after each read.
