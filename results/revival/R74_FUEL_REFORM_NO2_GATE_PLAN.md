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

## Amendment after review by a second analyst (2026-12-05, before any download). This section governs where it differs from the text above.
The review found that my event rule would count currency collapses as reforms, that my placebo drew from calmer
country-months than real reforms occur in and reported no placebo mean, that the April 2020 control could not fail,
that the 3% bar was unanchored, and that nothing fixed the order in which prices and satellite data are opened.

**Order (blindness).** Stage A uses price data only: the event list, bar 1 and the border-leg count are produced,
written to a file with its checksum and committed before any satellite file is opened. Stage B uses the frozen list.

**Event (replaces the definition above).** A gasoline event is the first month in which the retail gasoline price
rises by 20% or more over the previous month in both local currency and US dollars, in a series with no imputed or
carried-forward value in the previous 12 months and with a month-on-month change under 2% in at least 6 of those 12
months. Diesel events are defined the same way and listed separately; the main count is gasoline. A country with a
further rise of 20% or more in months 1 to 12 after an event keeps one event, flagged "staged", with the cumulative
12-month rise recorded. Usable: May 2019 to April 2024, outside February to December 2020. "Before the event" means
the mean of the three preceding months. Prices in US dollars are as the database gives them (official rates;
parallel-market prices are not seen, a stated limit).

**Bar 1 (replaces).** At least 25 usable gasoline events in at least 15 countries; at least 60 cities of 500,000 or
more in those countries; no single country holding more than 30% of those cities.

**Outcome (pins).** The public monthly-mean tropospheric column product, version recorded, with the quality
filtering applied by its producer. City value: mean of grid cells whose centres lie within 25 km. Each city's
calendar-month mean is taken over months outside 2020 and outside the 12 months after any real event in its
country. Pooled step: the mean over events of the mean over that country's cities (each event one vote), relative
to cities in the same World Bank region with no real event within 24 months.

**Placebo (replaces).** Every real event keeps its country and its cities. Each of 2,000 draws shifts all real
events by one common offset drawn from 13 to 30 months earlier or later, plus a jitter of up to 3 months per
country, keeping only draws in which no placebo window overlaps that country's real window or leaves the data.
Reported: the placebo mean, its 2.5th and 97.5th percentiles, the same leaving out each country in turn, and the
same excluding draws whose windows touch 2020.

**Smallest effect that matters.** 0.1 times the median log price rise of the usable events (a fuel-use response of
0.2 per unit of log price times half of urban nitrogen dioxide coming from road fuel; the prior-work notes span
0.01 to 0.38 per unit).

**Bar 2 (replaces).** Pass if the half-width (half the distance between the 2.5th and 97.5th percentiles) is at or
below the smallest effect that matters; marginal if at or below twice it; fail above twice. **Whatever the
half-width, fail if the absolute placebo mean exceeds half the smallest effect that matters.**

**Bar 3 (replaces the April 2020 control, which is kept only as a description).** Injection test: subtract 3% from
the treated cities' series from each placebo date onward and re-estimate; the design must recover a step between
1.5% and 4.5%.

**Bar 4 (border leg; replaces).** Counted in events, not event-neighbour pairs: at least 10 usable events having at
least one land neighbour whose dollar price was 30% or more higher before the event and at least 3 cities of
100,000 or more within 100 km of the shared border on the neighbour's side. And its own placebo half-width must be
at or below twice the smallest effect that matters; otherwise the leg is recorded as undecidable and dropped.

**Bar 5 (replaces).** The level shift at each known processing change, estimated across all cities, by World Bank
region. If regions differ by more than 1 point, the gate fails unless a consistently reprocessed product is used.

## Stage A result (price data only; `results/revival/r74a_fuel_price_events.json`, `r74a_events.csv`, checksum 223eabd3…; 2026-12-05). No satellite data were opened.
* Price file obtained normally: 113 months, about 144 countries, local-currency and dollar sheets. Imputed or
  carried-forward values are not marked in the file or its documentation beyond 31 annotated cells, so unmarked
  carry-forward cannot be detected; 27% of consecutive monthly prices are identical, as expected of administered
  prices.
* **Bar 1 fails.** Usable gasoline events: **21** against a bar of 25, in 20 countries (met), with 155 cities of
  500,000 or more (met; largest country 19%). Three of the 21 are artefacts by inspection of the list (a one-month
  spike in the Dominican Republic, rebounds after a dip in Ecuador and Nicaragua), which would leave 18. Median log
  rise 0.25. Nine of the 21 are staged. Diesel, listed separately as planned: 30 usable events.
* The amended rule did its job: 20 rises were removed because the dollar price did not rise with the local one.
* Well-known reforms the rule misses: Nigeria in June 2023 (the survey series is not stable enough beforehand and
  the official series stops), Indonesia in September 2022 (merged into an earlier event), Pakistan, Ghana and
  Lebanon (prices already moving every month).
* **Border leg fails its count:** 8 events against a bar of 10. Dropped, as the plan says.
* **Decision: the multi-country event study on discrete one-month jumps is closed at Stage A. Stage B is not run.**
  The bar is not relaxed, and I do not add diesel events to reach it after seeing the count.
* **Diagnosis.** The failure is of the design, not of the question. Clean one-month jumps of 20% in an otherwise
  stable price are rare; most price adjustment in these countries is staged or continuous, and the largest
  variation in pump prices in this period is not reform events at all but how far each country let the 2021–22
  rise in world oil prices through to the pump. A design that uses that variation is a different design and gets a
  new number (R76), a prior-work search of its own and a review before any satellite file is opened.
