# R64: the school-bus lottery as a paper of its own — plan (written 2026-12-05 before any of the steps below is run)

The paper's subject is what public money for clean vehicles buys, not procurement requirements. One randomised
allocation, followed as far as the data allow. Each step has its own stated rule; results are reported whatever
they show.

## Question
When a federal programme pays school districts to replace diesel buses with electric ones, and the money is handed
out by lottery, what does it add: how many buses that would not otherwise exist, how fast, for whom, at what cost,
and how much diesel and carbon it displaces?

## Steps
1. **Funding pool** (R54c, running): the 2022 comparison conditioned on the lottery's funding pool.
2. **Second round** (R64a). Replicate the 2022 design on the 2023 rebate lottery, if the agency's 2023 selectee
   list can be matched to district IDs and the adoption data identify that round's buses. Same sample rule
   (applicants by priority status), outcomes, fixed effects and inference as R54b/R54c. The 2023 waitlist is an
   agency file that was later removed from its site and recovered from a public web archive; that provenance is
   stated. Buses from the 2023 round were still being delivered in 2025, so "committed" is the headline outcome
   there and "delivered or operating" is reported as interim. Gate: at least 95% of prioritised selectees matched
   by exact name within state; balance not rejected at 5%. If the selectee list cannot be obtained as a file, the
   step is not run and the reason is recorded.
3. **Who converts an award into buses** (R64b). Two parts, kept apart:
   * randomised: the winner-minus-loser difference by enrolment tercile, locale (city, suburb, town, rural) and
     child-poverty tercile, each tested for equality across groups by permutation within state and pool;
   * descriptive, among winners: withdrawal or no delivery, and months to first delivery, by the same groups.
   These three splits are the only ones run.
4. **Diesel displaced, carbon and cost per tonne** (R64c; modelled and labelled so). Inputs fixed from published
   sources before computing, each quoted with its source: annual miles per school bus, diesel fuel economy, diesel
   carbon content, electric bus energy use, and grid emission factors by region for 2024–2025; bus service life as
   the programme assumes it. Output: tonnes of CO2 avoided per additional bus per year and over the service life;
   federal dollars per tonne, using the randomised difference (so non-additional buses are not credited). Low,
   central and high cases from the ranges in the sources, not from choices made afterwards. Non-CO2 pollutants are
   reported only if the same sources give factors.
5. **Checking the outcome data** (R64d). The adoption dataset is compiled from public announcements and may record
   federally funded buses better than others. Look for independent administrative counts of electric school buses
   by district (state education or transport agencies, state incentive programmes, vehicle registrations) for as
   many states as publish them; compare, by lottery arm, with the adoption dataset. Reported as a validation
   table; if non-selected districts are undercounted by more than selected ones, the headline is shown with that
   correction beside it.
6. Not attempted here: attendance, test scores (the data cannot decide yet, R55); spread to neighbours (R58).

## What would stop the paper
* Step 5 showing that the gap between arms is largely an artefact of the outcome data.
* Step 1 or 2 overturning the 2022 result.
* A published study of the same lotteries appearing in the meantime (none found by search on 2026-12-05).

## Step 1 result (R54c): the 2022 result holds within application type (+77.0 points, SE 3.4; +4.70 buses, SE 0.52).

## Step 3 result (R64b; `results/revival/r64b_school_bus_conversion.json`)
* **The effect on having any electric bus is the same everywhere.** Winner-minus-loser difference in the share of
  districts with a bus delivered or operating: 76 to 79 points across enrolment thirds, 74 to 83 across poverty
  thirds, 68 (city) to 93 (suburb) by locale. Equality tests: p = 0.90, 0.46, 0.36.
* **Buses per district differ with size, as awards do** (1.8, 3.9, 8.8 by enrolment third; p = 0.001).
* **Without an award, larger and urban districts find other money; small and rural ones mostly do not.** Losers
  with a bus delivered or operating / with any commitment: smallest third 6.5% / 19.7%, largest third
  12.5% / 35.1%; city 18.4% / 56.1%; rural 5.8% / 16.9%.
* **Among winners (descriptive), non-conversion is concentrated in small districts:** no bus from the round in
  16.8% of the smallest third against 6.2% of the largest; rural 14.9%, suburb 0 of 21. Median 12 months to first
  delivery (9 for the smallest districts).
* **Reasons on record** (agency reports to Congress): 76% of withdrawn applicants cited a school-board vote
  against the project; boards cited prices above the rebate, utility coordination and infrastructure cost, and
  concerns about maintenance and range. The inspector general found no significant supply-chain delay.
* Six equality tests were run with no multiplicity correction; only the bus-count ones reject, which is mechanical.
