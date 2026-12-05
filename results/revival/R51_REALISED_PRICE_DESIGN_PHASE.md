# R51: realised electricity price and street-light switch-off — design phase only (outcome masked)

Written 2026-12-05. Third design on this question; R49 (size bands) and R50 (contract dates from notices) are closed
and stay on the record. As in R50, no night-light or switch-off data are loaded in this phase, except the single
"too dim to classify" flag used to define the usable sample. The lead knows from R49 that switch-off rose with
commune size; exposure here is measured, not inferred from size.

## Idea
Measure each commune's price exposure directly: electricity spending in its accounts divided by metered electricity
use of public administration in that commune, by year. The change in that realised price between 2021 and 2023 is
the exposure. Its cause (tariff status, contract timing, syndicate cycle) need not be observed.

## Sentence each outcome would change (only if this phase passes and a second plan is committed)
* Effect: "A doubling of the price a commune actually paid for electricity raised its probability of switching off
  street lighting by X points; Y% of the response persisted after prices fell."
* No effect with a verified price contrast: "Communes whose electricity price doubled switched off no more than
  communes whose price barely moved."

## Design-phase tasks
1. Metered use. Grid operators' open data by commune, year and activity code: establish from the documentation and
   the data whether public lighting and municipal buildings fall under activity code 84 (public administration),
   the years covered, and how many communes are masked for statistical secrecy, by commune size.
2. Realised price 2019–2021 (pre-crisis): spending (account 60612, main budget; note annex budgets) ÷ metered MWh.
   Plausibility: median and spread against the regulated tariff of those years.
3. Exposure: change in log realised price 2021 → 2022 and 2021 → 2023. Its distribution; the share of its variance
   that lies between départements; its relation to commune size and other pre-2022 covariates.
4. Division bias check: the exposure uses 2021–2023 quantities; report the correlation between the change in log
   price and the change in log quantity, and an alternative exposure that holds quantity at its 2019–2021 mean.

## Stop rules (all must hold, else closed and logged)
* At least 5,000 classifiable communes with a realised price between EUR 50 and 600 per MWh in each of 2019–2021
  and 2023.
* Pre-crisis realised price is credible: 2021 median between EUR 100 and 250 per MWh and interquartile range no
  more than half the median.
* There is exposure to explain: standard deviation of the change in log price 2021 → 2023 at least 0.25, and at
  least 60 départements with 30 or more usable communes.
* Exposure is not just size: within headcount band and département, the change in log price correlates with 2021
  population, receipts and personnel spending at no more than 0.2 in absolute value; and the fixed-quantity
  exposure correlates with the main one at 0.6 or more.

## Design-phase result (2026-12-05; outcome never loaded; `results/revival/r51_design_phase.json`): rules 1 and 2 fail
* The metered data cannot give a commune's price. Activity code 84 is filled only for supply points above 36 kVA;
  street lighting at or below 36 kVA is filed under small-professional use with no public-lighting category. Spending
  covers all supply points, the denominator only the large ones.
* Implied "price" in 2021: median EUR 381 per MWh against a regulated tariff of about 128; spread 1.29 times the
  median (bar 0.5). Only 4,571 classifiable communes have a value in all four years (bar 5,000).
* Rules 3 and 4 pass (variation exists and does not track size within cells), but they describe a ratio that is not
  a price.
* Closed. This is the third design stopped by the same limit: a commune's electricity price or tariff status cannot
  be observed in open data. Under the project's own rule, that limit is now treated as real for these data. What
  would lift it: tariff status and contract prices from suppliers or energy syndicates, or the grid operator's
  public-lighting consumption by commune, which communes can see but which is not published.
