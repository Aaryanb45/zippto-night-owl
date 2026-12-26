# CFO decision memo — Zippto Night Owl

**Decision requested:** Should Zippto scale midnight-to-4 AM grocery delivery and the free-delivery promotion?

## Recommendation

**Do not expand night operations or free delivery uniformly yet.** Continue a controlled, city-specific optimization program. The service has repeat demand and the free-delivery experiment shows a statistically clear increase in night orders per assigned customer, but night unit economics are currently negative after all relevant costs.

## Evidence from the cleaned dataset

- There are **173,726 delivered orders since launch**, of which **29,343 (16.89%)** are night orders.
- Night average order value is **₹475.08**, versus **₹575.30** during the day.
- Night on-time performance is **80.31%**, compared with **66.58%** during the day.
- Night refund rate is **2.72%**, compared with **1.81%** during the day.
- Night contribution margin is **−₹24.36 per order**, while day contribution margin is **+₹94.88**.
- Hyderabad has the weakest night contribution margin at **−₹54.67 per order**, followed by Gurugram at **−₹53.49**.
- Night repeat rate is **85.72%** among customers with at least one night order.
- Free delivery is associated with **0.7467 night orders per assigned user**, versus **0.6501** in control: **+14.85% relative lift** (95% bootstrap CI **+10.22% to +19.79%**, Welch p-value **1.66 × 10⁻¹⁰**).

## What this means

Night delivery is attracting repeat customers and is performing better on on-time delivery, but lower AOV, higher refunds and fixed night-store costs outweigh the current revenue contribution. The experiment indicates that free delivery can stimulate demand; it does not show that the incremental orders cover the subsidy or create positive incremental profit.

## Recommended actions

1. **Optimize city footprint first.** Review Hyderabad and Gurugram store opening patterns, rider utilization, delivery radii and night demand concentration.
2. **Improve order density per store-night.** Consolidate low-volume coverage where service-level commitments allow; track store-night profitability, not just city totals.
3. **Replace blanket free delivery with targeted offers.** Test eligibility thresholds, basket-size thresholds and limited customer cohorts.
4. **Make profit the experiment success metric.** Extend the randomized test with contribution margin per assigned user as a primary outcome, alongside order frequency, AOV, refunds and retention.
5. **Set an expansion gate.** Require positive incremental contribution margin and stable service quality for multiple consecutive weeks before adding stores or cities.

## Risks and caveats

- Refund rows are separate negative-GMV records linked to their original orders.
- UTC timestamps are converted to IST; naive timestamps are treated as IST according to the dataset convention.
- Night-store costs include every night-enabled store-night, including zero-order store-nights.
- The experiment uses customer-level assignment and includes assigned users with zero night orders.
- A volume lift does not establish a profit lift; subsidy economics must be measured directly.
- The supplied observation window does not establish long-run retention or seasonality.

**Bottom line:** Preserve the demand opportunity, fix the negative night economics city by city, and scale only when incremental profit—not order growth alone—is demonstrated.
