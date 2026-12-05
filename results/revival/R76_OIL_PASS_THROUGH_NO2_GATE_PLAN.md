# R76: how far pump prices followed world oil prices, read in nitrogen dioxide over cities. Data gate (plan written 2026-12-05 after R74 closed, before any satellite file is opened)

## Where this comes from, stated plainly
R74 (discrete one-month price jumps) failed its event count: 21 usable events against a bar of 25. I have seen that
count and the list of events. I have not seen any satellite data. This is the one redesign allowed after a failed
gate. It is a different design, not the same one with a lower bar: it does not use events at all.

## The idea
Countries differ, for long-standing reasons of policy, in how far a change in the world oil price reaches the
pump: some pass it through within months, others hold the pump price fixed and absorb the difference in the budget.
Between early 2021 and mid-2022 the world oil price roughly doubled. Where prices passed through, driving became
dearer; where they were held, it did not. Nitrogen dioxide over cities is a measured trace of fuel burned.

## Sentence the paper would fill
"Across N cities in M oil-importing countries, each 10% of pump-price rise lowered nitrogen dioxide over cities by
X%; holding pump prices down during the 2021–22 oil-price rise left urban nitrogen dioxide Y% higher than it would
have been with the pass-through those same countries' neighbours allowed."

## Design, fixed now
* **Exposure (pre-determined):** each country's pass-through in December 2015 to December 2019: the sum of
  coefficients from a regression of the monthly change in the log local-currency pump price (gasoline, regular
  where available, else premium) on the current and three lagged monthly changes in the log of the Brent price in
  local currency, bounded to the range 0 to 1.2. Countries need at least 36 months of pre-period prices.
* **Shock:** the monthly Brent crude price.
* **First stage (prices only):** log pump price on exposure times log Brent, with country effects and World Bank
  region-by-month effects, January 2021 to December 2023, errors clustered by country.
* **Outcome:** as pinned in R74's amendment (city mean within 25 km, logs, city calendar-month means removed).
* **Reduced form:** city log nitrogen dioxide on exposure times log Brent, with city effects, region-by-month
  effects and income-group-by-month effects; May 2018 to April 2025, leaving out February to December 2020.
* **Main sample:** net oil importers, defined from pre-period trade data; exporters are reported separately,
  because a high oil price raises their incomes as well as their neighbours' fuel bills.

## Order
**Stage A, prices only:** exposure for every country, the first stage, bars 1 and 2; written to a file with its
checksum and committed before any satellite file is opened. **Stage B, satellite data:** bars 3 to 5. The real
reduced-form coefficient is not computed or printed in either stage.

## Bars, fixed now
1. **Coverage:** at least 80 countries with an exposure, at least 50 of them net importers, and at least 400 cities
   of 500,000 or more in the importers. Exposure must vary: its standard deviation across importers at least 0.2.
2. **First stage:** F statistic of at least 20, and a correlation of at least 0.4 between pre-period exposure and
   the realised pass-through of January 2021 to June 2022.
3. **Precision:** exposures are permuted across countries within World Bank region (2,000 draws) and the reduced
   form re-estimated on the real satellite data each time; the half-width is half the distance between the 2.5th
   and 97.5th percentiles. Smallest effect that matters: 0.1 (a response of nitrogen dioxide of 0.1 per unit of log
   pump price) times the first-stage coefficient. Pass if the half-width is at or below it; marginal up to twice;
   fail above. Fail whatever the half-width if the absolute mean of the permuted coefficients exceeds half of it.
4. **Injection:** build a copy of the city series in which a response of exactly 0.1 per unit of predicted log
   pump price is added to noise taken from a permuted assignment; the design must recover between 0.05 and 0.15.
5. **Instrument processing changes:** the level shift at each known change by region; if regions differ by more
   than 1 point the gate fails unless a consistently reprocessed product is used.

## What would close what
* Bar 1 or 2 failing closes this design: without a strong, pre-determined exposure there is nothing to read.
* Bar 3 failing closes the monthly city design; no further redesign is allowed under this line, and the lead closes.
* Bars 4 or 5 failing close the outcome variable as built.

## Threats to be handled in the estimation plan, not here
Countries that hold prices down differ in income, growth and pandemic recovery; currency crises move both the
local oil price and economic activity; exposure may drift after 2019; nitrogen dioxide also comes from power and
industry; weather.
