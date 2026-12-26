# Methodology and metric definitions

## Time and cohort rules
- Night: order timestamp in IST from 00:00 inclusive to 04:00 exclusive.
- Day: all other IST hours.
- Since launch: order timestamp on or after 28 September 2026 00:00 IST.
- UTC timestamps are identified by a trailing `Z` and converted to Asia/Kolkata.
- Naive timestamps are treated as IST.

## Cleaning
1. Preserve the supplied source files under `data/raw/`.
2. Deduplicate by `order_id`, preferring the `app` source row when duplicate source copies exist.
3. Normalize city spelling to Bengaluru, Mumbai, Gurugram and Hyderabad.
4. Exclude test, cancelled, refunded and other non-delivered rows from the delivered-order fact table.
5. Link refund rows to original orders by removing the `-R` suffix. Refund GMV is the absolute sum of negative refund GMV rows.
6. Keep a delivered order even if it has a linked refund; subtract the linked refund from net GMV and net revenue.

## Unit economics
Net revenue = gross margin rate × (GMV − discount − linked refund GMV) + delivery fee.

Contribution margin = net revenue − rider cost − packaging cost − allocated night-store cost.

Rider costs are assigned by IST hour from `cost_rider_by_hour.csv`. Packaging cost and gross margin rate come from `cost_sheet.json`.

Night-store cost is calculated as:
`night-enabled stores in city × calendar nights since launch × ₹2,300`.
This includes store-nights with no orders. City night-store cost is allocated across that city's delivered night orders over the analysis period. Day orders receive no night-store cost.

## Experiment
- Assignment is at customer level.
- Denominator includes every assigned customer, including those with zero night orders.
- Outcome: delivered night orders since launch per assigned user.
- Relative lift = treatment mean / control mean − 1.
- Welch's unequal-variance t-test and a percentile bootstrap confidence interval are reported as supporting uncertainty measures.

## Caveats
- AOV uses delivered GMV before refunds; refund rate is reported separately.
- Refunds are attributed to the original order's time band and city.
- The experiment's order-volume lift does not by itself establish profit lift.
