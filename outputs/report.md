# Zippto Night Owl: decision report

**Scope.** Local analysis of the provided v1.1 files. Night is 00:00–04:00 IST; launch begins 28 September 2026. Orders are deduplicated, test rows removed, city names normalized, timestamps converted/assigned to IST, and delivered orders retained. Refund rows are linked separately.

## Data quality

- Raw rows: 340,249; duplicate order rows removed: 3,702; remaining unique order IDs: 336,547. Duplicate key was `order_id`; first row retained.
- Timestamp handling: 102,224 raw rows had explicit `Z` (UTC) timestamps. These were converted to IST; timestamps without zone were treated as IST based on the dataset conventions. Hour bucketing happened only after conversion.
- City cleanup: 57,029 raw rows needed alias/case/spacing normalization across 13 source spellings; all mapped to four cities, with 0 unknowns.
- Test rows: 917 in raw input; 900 remained after deduplication and were excluded. Status counts after dedupe: DELIVERED 317,851, REFUNDED 10,005, CANCELLED 8,691.
- Refunds appear as negative `REFUNDED` rows with `-R` IDs; those were linked to parent delivered orders. Refund amount was capped at delivered GMV. Delivered answer population: 316,981.

## Answers to the 12 questions

| # | Answer | Query logic |
|---:|---|---|
| 1 | 316,981 | `COUNT(*) after dedupe, test exclusion, city normalization, delivered-only filter` |
| 2 | Bengaluru: ₹32,123,771.74; Mumbai: ₹29,164,027.49; Gurugram: ₹17,017,372.66; Hyderabad: ₹16,815,852.52 | `SUM(gmv - linked_refund_gmv) GROUP BY city ORDER BY net_gmv DESC` |
| 3 | 16.89% | `COUNTIF(night)/COUNT(*) since launch` |
| 4 | Night ₹475.08; day ₹575.30 | `AVG(gmv) GROUP BY night` |
| 5 | Night 80.31%; day 66.58% | `AVG(delivered_minutes <= promised_minutes) GROUP BY night` |
| 6 | Night −₹21.52; day ₹97.17 | `AVG(net_revenue - rider - packaging - allocated night store cost) GROUP BY night; store-nights built from all enabled stores x calendar nights` |
| 7 | Hyderabad (−₹52.14/night order) | `GROUP BY city on night orders, ORDER BY AVG(contribution_margin) ASC` |
| 8 | 85.72% (7,687/8,968) | `Customers with >=1 night order; share with COUNT(*) >=2` |
| 9 | Night 2.72%; day 1.81% | `SUM(linked refunded GMV)/SUM(GMV) GROUP BY night` |
| 10 | 3,702 | `COUNT(order_id)-COUNT(DISTINCT order_id), keep first source row` |
| 11 | 102,224 | `COUNT(*) WHERE created_at ends in Z (UTC-stamped raw rows)` |
| 12 | Free 0.7467; control 0.6501; lift 14.85% | `SUM(night_orders)/assigned_users by randomized group; lift=free/control-1` |

## Unit economics

Revenue formula: `0.22 × (GMV − discount) + delivery fee`. Contribution then subtracts rider cost by IST hour and ₹7 packaging per order. The ₹2,300 fixed cost is charged to each night-enabled store for each calendar night since launch. Each store-night cost is spread across its orders; zero-order store-nights are pooled over that city’s night orders. In this data, zero-order enabled store-nights: 0. Night orders are margin negative. Aggregate cost and city/hour details are in `unit_economics.csv`.

## Experiment readout

Assignment users: free delivery 21,098, control 20,902. City mix is consistent with randomization (chi-square p=0.492). Night orders per assigned user: 0.7467 vs 0.6501; lift 14.85%. The difference is 0.0966 orders/user (95% CI 0.0670 to 0.1262; p<0.001). Conversion differs by 0.04 percentage points (95% CI −0.55 to 0.63; p=0.89). Total orders per assigned user are +0.1292 (95% CI 0.0635 to 0.1949; p=0.00012). GMV per assigned user is +₹73.97 (95% CI ₹35.99 to ₹111.95; p=0.00014). Contribution per assigned user is −₹14.16 (95% CI −₹20.39 to −₹7.93; p=0.0000084). AOV among purchasers: free ₹563.12; control ₹560.75; difference ₹2.38 (95% CI −₹1.01 to ₹5.76; p=0.17). AOV is conditional on purchasing, so interpret descriptively.

Weekly night orders per assigned user show a narrowing free/control gap, reaching near parity in the last observed week; this suggests a possible novelty fade but is not conclusive. See `experiment_weekly.csv`. Assignment is customer-level; analysis assumes no cross-group interference.

## CFO memo

**Decision:** Do not scale night delivery as currently configured; redesign the unit economics and validate the demand benefit before expanding.

1. Night contribution margin averages −₹21.52 per order versus ₹97.17 by day.
2. Night orders represent 16.89% of post-launch orders; night repeat rate is 85.72%.
3. Free-delivery night orders per assigned user changed 14.85% relative to control, with a statistically significant increase in night frequency but lower contribution per assigned user.

**Risks:** contribution conclusions depend on allocating fixed night-store costs across orders; AOV is conditional on conversion; city/week experiment slices are less precise than the overall result. Observational repeat rate does not establish causal habit.

## AI judgment

AI assisted with parsing the brief and drafting the analysis. I checked formulas against the supplied question definitions and cost sheet and reconciled row counts. One failure caught during validation was assuming refund IDs directly matched order IDs; the data appends `-R`, so those refunds needed parent-ID linkage. Another risky assumption would be treating naive timestamps as UTC; only `Z`-stamped values were converted from UTC.
