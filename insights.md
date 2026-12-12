# Insights: Where does a kale wholesaler make (and lose) money?

Data: real daily sales, farm purchase and cost records from a family kale wholesale business (Apr 2022 - Dec 2025).
All figures below come from the **mock dataset** (names turned into codes, all money multiplied by one hidden constant).
Quantities (bags) and dates are unchanged. Ratios such as margin share and demand index are not affected by the constant.
Scope: **usable credit sales only** (4.49M bags, usable rows after cleaning). Cash sales are excluded because daily cash revenue is incomplete and does not reconcile with the 2023 P&L. Margin per bag = selling total - farm buy price x bags.

## 1. Bangkok buys 23% of the bags but gives only 6% of the margin

| Channel | Share of bags | Share of margin | Margin per bag |
|---|---|---|---|
| Ratchaburi | 65% | 81% | 40.7 - 50.4 (by year) |
| Nakhon Pathom | 12% | 13% | 36.8 - 41.5 |
| Bangkok | 23% | 6% | 7.7 - 10.0 |

One Bangkok customer (C0003) buys 920,349 bags, about 20% of all bags, at only 8.1 baht margin per bag.
Between 23% and 38% of Bangkok rows each year lose money, against under 1.2% in Ratchaburi.
**Action to test:** ask whether Bangkok volume is worth its price, or whether a small price rise there is possible.

## 2. Big orders and a few big customers get the lowest margin

- Margin per bag falls with order size: 51 baht for orders of 20 bags or fewer, 32 baht for orders above 300 bags.
- Among 56 big customers (10,000+ bags) in Ratchaburi, 7 are more than 8 baht per bag below the median of 47.7.
- If those 7 were moved up to the median, the extra margin would be about 7.9M (mock baht), around 6% of Ratchaburi margin.

## 3. Only Chinese New Year shows a reliable "buy more before the holiday" effect

Demand index = daily bags / normal level of that period / weekday effect (1.0 = normal).

- **Chinese New Year:** the week before is 25% above normal, and it is above normal in 3 of 3 years. Peak is 3 days before (index 2.2). About 5,400 extra bags in that week.
- **New Year:** +35%, but above normal in only 2 of 3 years, so it is not reliable.
- Songkran (+14%), Moon Festival, Sart Chin, vegetarian festival, long weekends and Qingming: no consistent effect.
- Season: demand is highest in the rainy season in 3 of 4 years. Buying price, selling price and margin per bag do **not** follow a season in a reliable way (the same season is highest in only 1-2 of 4 years).

The shop's belief "sales are higher before special days" is only supported for Chinese New Year.

## 4. What this means for planning

Chinese New Year is the one event worth putting into a demand forecast as a feature. Other events and seasons should be tested,
but should not be assumed to help. Weather shows negligible association in the notebook analysis (largest absolute correlation about 0.07), but this is not evidence that weather has no causal effect.

## Limits

- Only 3-4 occurrences per event, so no statistical test is possible. Results show a pattern, not proof.
- Only 4 years for season checks. A season that wins in 1-2 years is treated as no season effect.
- Weather (Kanchanaburi rain and temperature) was analysed using the saved weather series: strongest absolute Spearman correlation with short-term credit-demand, buying-price, selling-price or margin indices is about 0.07 (negligible). This is one location estimate and correlation does not prove absence of a causal effect.
- Cash sales are excluded from these results. The daily cash revenue in the profit table is about 10x the cash line in the 2023 P&L (26.2M vs 2.6M for Jan-Jun 2023), so cash performance is outside the scope until the records can be reconciled.
- About 23% of cash days in 2022 (13% in 2025) have revenue or quantity missing, and credit rows without a unit price are dropped (74 rows).
- Buy price comes from the farm file by destination group. Transport is already net in the Nakhon Pathom and Bangkok totals, so margin there is after transport, but labour and other costs are not included.
- Mock data: use the ratios and shares. Do not read the baht amounts as the real business.
