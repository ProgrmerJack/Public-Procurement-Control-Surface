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

## Amendment after review by a second analyst (2026-12-05, before Stage A). This section governs where it differs from the text above.
**The reviewer's verdict, recorded as given:** run Stage A, which is cheap and uses prices only; Stage B will
probably fail on precision (its rough calculation puts the half-width near 0.14 against a threshold near 0.04);
and even a pass would leave a thin causal reading, because there is essentially one global shock, the 2021–22 oil
rise, which coincided with the pandemic recovery, multiplied by a country trait that sorts with development and
market orientation. I accept that assessment. Stage A is run because it can close the design without opening any
satellite data, not because I expect a pass.

**What the review found wrong.** The lag regression cannot estimate pass-through from 45 monthly observations when
prices move in a few steps (27 countries have six or fewer price changes in the pre-period); oil priced in local
currency turns a devaluation into an oil shock; bar 1 could not fail; the first stage and the exposure come from
the same file, so unmarked flat series manufacture both; the permutation null understates confounded noise (the
same flaw as an earlier gate here) and can leak the real coefficient in small regions; the injection bar mixed
units; "importer", "realised pass-through" and "1 point" were undefined.

**Exposure (replaces).** For each country, one frozen gasoline series (regular; premium where regular is absent).
Exposure is the change in the log US-dollar pump price between the three months centred on February 2016 and the
three centred on October 2018, divided by the change in the log US-dollar Brent price over the same window. No
bounding or clipping; a country missing either endpoint is dropped. A second, coarse exposure: the share of months
with exactly no change in the local-currency price, December 2015 to December 2019 (an administered-price
indicator when one half or more).

**Importers (defines).** A country is an oil exporter when fuels are 20% or more of its merchandise exports on the
2015–2019 mean of the World Bank's indicator; countries without the indicator are left out of the main sample.
Income groups and regions are the World Bank's 2019 classification.

**Stage A bars (replace bars 1 and 2). Prices and country classifications only.**
A1. At least 70 importing countries with an exposure.
A2. **Reliability:** the same ratio computed separately over the two halves of the window (February 2016 to June
    2017; June 2017 to October 2018) must correlate at 0.6 or more across countries.
A3. **Not just development and region:** regress exposure on region, 2019 income group, 2016–2019 currency
    depreciation and consumer-price inflation. The residual standard deviation must be at least 0.1, and the
    R-squared is reported. **If the R-squared is 0.7 or more the design closes here:** the exposure would be a
    relabelling of region and income.
A4. **It predicts the 2021–22 response:** realised pass-through is the same ratio between the three months centred
    on January 2021 and the three centred on June 2022. Its correlation with the pre-period exposure must be 0.4 or
    more, and a country-level regression of the 2021–22 change in the log dollar pump price on exposure, with
    region and income-group effects, must give an F statistic of 20 or more. Also reported: the same after
    dropping countries whose pre-period series has six or fewer price changes.
If any of A1 to A4 fails, the design closes and no satellite file is opened.

**Stage B is not specified here.** If Stage A passes, the Stage B specification (precision from a country-clustered
wild bootstrap with the null imposed, pass when 2.8 standard errors are at or below 0.1 times the first-stage
slope; a multi-draw injection test in consistent units; the handling of the pandemic and of the July 2021
processing change) is written then and reviewed before any satellite file is opened.

**What a failure would mean.** It would close this design. With the event design already closed, the fuel-price
lead would then close for this project: the question is sound, but in this period it offers either too few clean
events or one global shock that cannot be separated from the pandemic recovery.

**The sentence.** Its second half ("left urban nitrogen dioxide Y% higher than…") needs the further assumptions
that the oil price acts on cities only through the pump price and that the response is the same in countries that
hold prices and those that do not. If the design is ever run, that half is stated as conditional on them.

## Stage A result (prices and classifications only; `results/revival/r76a_pass_through_exposure.json`; checksum of the exposure file b74f4db5…; 2026-12-06). No satellite data were opened.
| Bar | Required | Found | |
|---|---|---|---|
| A1 importing countries with an exposure | 70 | 66 | not met |
| A2 reliability across the two halves of the window | 0.6 | 0.43 (importers); 0.24 (all) | not met |
| A3 not just region and income | residual SD 0.1 or more; R-squared under 0.7 | residual SD 0.12; R-squared 0.67 (importers) | met, narrowly |
| A4 predicts the 2021–22 response | correlation 0.4 or more; F of 20 or more | correlation 0.20; F 4.4 (0.95 without near-frozen series) | not met |

* 95 countries have both endpoints of the 2016–2018 window; 66 are importers, 27 exporters.
* The lowest "exposures" among importers are currency collapses, not price policy (Congo, Argentina, Uzbekistan,
  Turkey): the dollar pump price fell while oil rose.
* **The design closes.** A country's pass-through in 2016–2018 is not a stable trait: it agrees with itself only
  weakly across two halves of the same oil-price rise, and it barely predicts what the same country did in
  2021–22. There is no dependable exposure to multiply the oil price by.
* **The fuel-price lead closes for this project.** Diagnosis: the question is sound, but in this period public data
  offer either too few clean discrete reforms (R74: 21 against 25) or one global shock with no stable country
  trait to sort on (this gate). Neither failure can be repaired from the price file; a third design would be
  fishing. It would reopen with city-level fuel prices or with a dated register of administered-price decisions.
* The prior-work search for this redesign, which a usage limit interrupted, is not resumed.
