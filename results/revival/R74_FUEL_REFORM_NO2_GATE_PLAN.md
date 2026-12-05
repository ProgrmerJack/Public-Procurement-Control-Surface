# R74: fuel-price reforms read in satellite nitrogen dioxide. Data gate (plan written 2026-12-05 before any download)

## Sentence the paper would fill
"Across N administered fuel-price rises in M countries since 2019, nitrogen dioxide over cities fell by X% per 10%
rise in the pump price, and by Z% over border cities of neighbours that had been supplied with cheaper fuel."

## What this gate decides
Whether there are enough clean events and enough precision to estimate that. **It estimates nothing at the real
event dates.** Precision comes from placebo dates.

## Data (each must open normally; no account, no form)
* Monthly retail gasoline and diesel prices by country: the World Bank's global fuel prices database (December 2015
  to April 2025).
* Monthly mean tropospheric nitrogen dioxide from the TROPOMI instrument, global grid, May 2018 onward, from the
  Dutch satellite data service's public archive (about 4 MB a month).
* Cities with coordinates and population: an open gazetteer (cities of 500,000 or more for the main design;
  100,000 or more for the border leg). Country borders: an open boundary file.
If the price file cannot be downloaded after one polite retry, the gate stops and I ask the author for that one file.

## Definitions fixed now
* **Event:** a month in which the local-currency retail price of gasoline or diesel rises by 20% or more over the
  previous month, in a country whose price changed by less than 2% in at least 6 of the previous 12 months (an
  administered price). Rises within 12 months of an earlier event in the same country are merged into the first.
  Usable events fall between May 2019 and April 2024, so that 12 months of satellite data lie on each side.
  Events dated February to December 2020 are counted separately and kept out of the main count. Price cuts of 20%
  or more are counted separately.
* **City outcome:** the mean nitrogen dioxide column within 25 km of the city centre, in logs, with each city's
  calendar-month average removed.
* **Step measure:** mean of the 12 months after minus the 12 months before, relative to cities in the same world
  region without an event within 24 months.
* **Placebo precision:** 2,000 draws, each assigning the same number of pseudo-events to random country-months
  without a real event within 24 months; the standard deviation of the pooled step across draws gives the
  half-width (1.96 times it).

## Bars, fixed now
1. **Events:** at least 25 usable events in at least 15 countries, with at least 60 cities of 500,000 or more in
   those countries.
2. **Precision:** pooled half-width at or below 3% of the nitrogen dioxide column. Between 3% and 6%: marginal;
   report the smallest price rise the design could detect assuming a fuel-use response of 0.2% per 1% price and
   half of urban nitrogen dioxide from road fuel, and say that only large reforms are decidable. Above 6%: fails.
3. **Positive control (a known result, not the question):** April 2020 against April 2019, mean change across
   cities, must be a fall of at least 10%. If not, the pipeline is not measuring fuel burning and the gate fails
   whatever the rest shows.
4. **Border leg (separate; its failure drops only that leg):** at least 10 usable events with a land neighbour
   whose price in US dollars was at least 30% higher before the event, and at least 3 cities of 100,000 or more
   within 100 km of that border on the neighbour's side.
5. **Instrument changes:** the size of the level shift at the two processing changes, measured across all cities;
   reported, and absorbed by common month effects.

## What would close what
* Bar 1 failing closes the multi-country design; the question would survive only as case studies, which are
  already being done by others, so the lead would close.
* Bar 2 failing above 6% closes the design; a redesign on daily data would be a new number.
* Bar 3 failing closes the outcome variable, not the question.

## Limits known in advance
Country-level prices, not city prices; parallel-market prices are not seen; reforms often come with currency
crises, which the event definition does not remove (to be handled in the estimation plan, not here).
