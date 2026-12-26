-- Zippto Night Owl: reproducible business-question queries.
-- Run after: python -m src.pipeline
-- Database: data/processed/zippto.duckdb
-- clean_orders contains delivered, non-test, deduplicated orders.
-- Night means 00:00–03:59 IST; since_launch starts 2026-09-28 IST.

-- Q1. Delivered orders after cleaning (all 16 weeks).
SELECT COUNT(*) AS delivered_orders
FROM clean_orders;

-- Q2. Net GMV by city since launch, ranked.
SELECT city,
       SUM(gmv) AS delivered_gmv,
       SUM(refund_gmv) AS refunded_gmv,
       SUM(net_gmv) AS net_gmv
FROM clean_orders
WHERE since_launch
GROUP BY city
ORDER BY net_gmv DESC;

-- Q3. Share of night orders since launch.
SELECT 100.0 * COUNT(*) FILTER (WHERE is_night) / COUNT(*) AS night_order_share_pct
FROM clean_orders
WHERE since_launch;

-- Q4. Average order value of night and day orders since launch.
SELECT CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS time_band,
       AVG(gmv) AS average_order_value
FROM clean_orders
WHERE since_launch
GROUP BY is_night
ORDER BY is_night DESC;

-- Q5. On-time percentage by time band.
SELECT CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS time_band,
       100.0 * AVG(CASE WHEN is_ontime THEN 1.0 ELSE 0.0 END) AS on_time_pct
FROM clean_orders
WHERE since_launch
GROUP BY is_night
ORDER BY is_night DESC;

-- Q6. Contribution margin per order by time band.
-- Includes store-night costs allocated across city night orders, including
-- zero-order store-nights in the city cost numerator.
SELECT CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS time_band,
       AVG(contribution_margin) AS contribution_margin_per_order,
       SUM(contribution_margin) AS total_contribution_margin,
       COUNT(*) AS delivered_orders
FROM clean_orders
WHERE since_launch
GROUP BY is_night
ORDER BY is_night DESC;

-- Q7. City with the most negative night contribution margin per order.
SELECT city, AVG(contribution_margin) AS night_cm_per_order
FROM clean_orders
WHERE since_launch AND is_night
GROUP BY city
ORDER BY night_cm_per_order ASC
LIMIT 1;

-- Q8. Night repeat rate.
WITH customer_nights AS (
  SELECT customer_id, COUNT(*) AS night_orders
  FROM clean_orders
  WHERE since_launch AND is_night
  GROUP BY customer_id
)
SELECT 100.0 * COUNT(*) FILTER (WHERE night_orders >= 2) / COUNT(*) AS night_repeat_rate_pct
FROM customer_nights;

-- Q9. Refund rate by original order time band.
SELECT CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS time_band,
       100.0 * SUM(refund_gmv) / SUM(gmv) AS refund_rate_pct
FROM clean_orders
WHERE since_launch
GROUP BY is_night
ORDER BY is_night DESC;

-- Q10. Duplicate order rows removed from raw input.
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_rows_removed
FROM raw_orders;

-- Q11. Raw rows with timestamps stamped in UTC (trailing Z).
SELECT COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE ends_with(created_at, 'Z');

-- Q12. Night orders per randomized assigned user and relative lift.
WITH user_nights AS (
  SELECT customer_id, COUNT(*) AS night_orders
  FROM clean_orders
  WHERE since_launch AND is_night
  GROUP BY customer_id
),
assigned AS (
  SELECT a.customer_id, a.experiment_group,
         COALESCE(n.night_orders, 0) AS night_orders
  FROM experiment_assignment a
  LEFT JOIN user_nights n USING (customer_id)
)
SELECT experiment_group,
       COUNT(*) AS assigned_users,
       SUM(night_orders) AS night_orders,
       AVG(night_orders) AS night_orders_per_assigned_user
FROM assigned
GROUP BY experiment_group;
