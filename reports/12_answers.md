# Zippto Night Owl — 12 Business Questions Answer Table

**Analysis basis:** cleaned, delivered, non-test orders; timestamps normalized to IST; launch cohort begins 28 September 2026. Currency is INR.

| # | Business question | Answer | Calculation |
|---:|---|---|---|
| 1 | Delivered orders after cleaning, all 16 weeks | **316,981** | Deduplicated order IDs, delivered status, test orders excluded. |
| 2 | Net GMV by city since launch | **1. Bengaluru ₹32,123,771.74** · **2. Mumbai ₹29,164,027.49** · **3. Gurugram ₹17,017,372.66** · **4. Hyderabad ₹16,815,852.52** | Delivered GMV less linked refunds, ranked descending. |
| 3 | Share of night orders since launch | **16.89%** (29,343 of 173,726) | Night is 00:00–03:59 IST. |
| 4 | Average order value, night vs day | **Night ₹475.08** · **Day ₹575.30** | Mean delivered GMV; refund rate is shown separately. |
| 5 | On-time %, night vs day | **Night 80.31%** · **Day 66.58%** | Delivered minutes less than or equal to promised minutes. |
| 6 | Contribution margin per order, night vs day | **Night −₹24.36** · **Day +₹94.88** | Net revenue less rider cost, packaging and allocated night-store cost. All store-nights are included, even with zero orders. |
| 7 | City with most negative night contribution margin | **Hyderabad: −₹54.67 per night order** | Lowest city-level mean night contribution margin. |
| 8 | Night repeat rate | **85.72%** (7,687 of 8,968 night customers) | Customers with at least two night orders divided by customers with at least one night order. |
| 9 | Refund rate, night vs day | **Night 2.72%** · **Day 1.81%** | Linked refunded GMV divided by delivered GMV, attributed to original order time band. |
| 10 | Duplicate order rows removed | **3,702** | Raw rows less unique order IDs. |
| 11 | Raw rows with UTC timestamps | **102,224** | Raw `created_at` values ending in `Z`, before deduplication. |
| 12 | Night orders per assigned user; free delivery vs control | **Free delivery 0.7467** (15,754 / 21,098 users) · **Control 0.6501** (13,589 / 20,902 users) · **Lift +14.85%** | All randomized assigned users included, including users with zero night orders. 95% bootstrap CI for relative lift: **+10.22% to +19.79%**; Welch p-value **1.66 × 10⁻¹⁰**. |

## Executive interpretation

The night service has repeat demand and the free-delivery group placed more night orders per assigned user. However, the average night contribution margin is **−₹24.36 per order**, compared with **+₹94.88 during the day**. Hyderabad and Gurugram are the weakest night cities. The evidence supports targeted operational optimization and controlled offer testing, not unconditional expansion.

The free-delivery result is a demand lift, not proof of profit lift. Before scaling, calculate incremental contribution margin after the delivery-fee subsidy and validate the result over additional weeks.

## Reproducibility

- Run `python -m src.pipeline` to regenerate the cleaned model and answer table.
- Run the SQL equivalents in `sql/answers.sql`.
- The Streamlit dashboard's “12 business questions” page reads the same analytical model.
- Metric definitions and assumptions are documented in `reports/methodology.md`.
