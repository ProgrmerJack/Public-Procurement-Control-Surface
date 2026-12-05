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

## Inputs found (2026-12-05; `research_notes/School bus lottery inputs/notes.md`) and what they change
* **Step 2 (2023 round) waits on one file.** The agency publishes the 2023 selectees only through an interactive
  table with an Excel export; there is no static file. The adoption dataset labels that round's buses ("Rebate
  Program Round 3", 3,381 buses), which identifies winners who proceeded but not those who withdrew. An exact
  intention-to-treat comparison needs the exported selectee table. Not run until it is supplied.
* **Step 5 (checking the outcome data) cannot be completed from open sources.** Independent district-level counts
  exist for few states and disagree in both directions: Florida's inventory lists 80 electric buses where the
  adoption dataset has 182; Massachusetts' registry 18 against 55; New York's state voucher list has 409 approved
  buses in 67 districts, of which 45 are completed, with names only. There is no sign of a general undercount of
  non-federal buses, and no clean validation either. One targeted check is specified below.
* **Step 4 parameters, with the case rule fixed here before computing** (the rule applies the plan's "ranges in the
  sources" mechanically):
  * annual miles per bus: 7,069 (state registry), 10,000 (the programme's own figure), 14,084 (national
    laboratory and journal sources);
  * diesel fuel economy: 6.32, 6.59, 7.36, 7.4 miles per gallon across sources;
  * diesel CO2: 10.21 kg per gallon (agency factor);
  * electric bus energy use: 1.35 (on-board), 1.54 (assumed in a journal study), 2.2 and 2.38 (metered) kWh per mile;
  * grid: 767.2 lb CO2 per MWh, US average, latest agency edition (data year 2023); subregions range 242–1,543;
  * service: 5 years required by the programme; 15 years assumed by the agency.
  * **Cases.** Central: 10,000 miles, the median of the sourced fuel economies and of the sourced energy-use
    values, US-average grid. Low savings: lowest miles, highest fuel economy, highest energy use. High savings:
    highest miles, lowest fuel economy, lowest energy use. Grid: US average in all three, with the subregion
    extremes as a separate sensitivity on the central case. Both service lengths reported. Dollars per additional
    bus from R54b with its interval. Tailpipe and grid CO2 only; a published life-cycle figure (181 t CO2e less per
    bus) is quoted beside the result, not used in it.

## R64d: one targeted check of the outcome data (specified before running)
New York has the largest state programme with a district list. Among New York's 2022 lottery applicants, by arm:
how many districts appear on the state voucher list (approved; completed), and how many of those the adoption
dataset records with a non-federal bus at any stage. Name matching within the state, exact after normalisation,
ambiguous names listed and not assigned. Reported as counts; it bounds the undercount for one state only.

## Step 4 result (R64c; MODELLED; `results/revival/r64c_carbon_cost.json`, `r64c_parameters.csv`; 2026-12-05)
* **Deviation from the list above, by the rule in the executor's brief (fixed before running): a value is used only
  if the notes hold it with a source quote.** The 1.35 kWh per mile in my list was my own midpoint of a sourced
  range ("1.3 to 1.4") and is not a sourced value. It is dropped from the primary calculation: the energy-use
  values are 1.54, 2.2 and 2.38, so the central case uses 2.2 and the high-savings case 1.54. A variant that keeps
  1.35 is stored beside it (central 8.13 t per bus-year; high savings 16.14 t).
* **Federal dollars per additional bus in service** (R54b, estimation sample of 365 winners in states with both
  arms): USD 462,369 (interval 381,901–585,800 from the standard error of the difference in buses).
* **Net CO2 avoided and federal dollars per tonne, tailpipe and grid only, no discounting:**

  | Case (US-average grid unless stated) | t CO2 per bus-year | over 5 years | over 15 years | USD per t, 5 years | USD per t, 15 years |
  |---|---|---|---|---|---|
  | Central (10,000 miles; 6.975 mpg; 2.2 kWh/mile) | 6.98 | 34.9 | 104.7 | 13,244 (10,940–16,780) | 4,415 (3,646–5,593) |
  | Low savings (7,069; 7.4; 2.38) | 3.90 | 19.5 | 58.5 | 23,720 (19,592–30,052) | 7,907 (6,531–10,017) |
  | High savings (14,084; 6.32; 1.54) | 15.21 | 76.0 | 228.1 | 6,082 (5,023–7,705) | 2,027 (1,675–2,569) |
  | Central, cleanest grid subregion (242 lb/MWh) | 12.22 | 61.1 | 183.3 | 7,566 (6,249–9,586) | 2,522 (2,083–3,195) |
  | Central, dirtiest grid subregion (1,543 lb/MWh) | −0.76 | −3.8 | −11.4 | none (emissions rise) | none |

* Central case per bus-year: 1,434 gallons of diesel (14.64 t CO2) replaced by 22,000 kWh (7.66 t CO2).
* **Programme level:** 4.82 additional buses per selected district × 365 districts = 1,758 additional buses in
  service (1,387–2,128); 12,273 t CO2 per year in the central case (6,853 low; 26,726 high).
* A published life-cycle estimate (181 t CO2e less per bus) is stored beside the result and not used in it.
* Checked: the central case by hand to nine decimal places; every quote in the parameters file against the notes;
  six deliberately wrong unit inputs each raise an error. I re-derived all five rows and the dollar interval by
  hand; they match.
* **What it shows (my reading):** across every pre-fixed case the federal cost is USD 2,000–24,000 per tonne of
  CO2, and at the metered energy use the saving disappears on the most carbon-intensive grid. The interval on
  dollars carries only the sampling error of the lottery difference; the spread across cases is far wider and is
  modelled, not estimated. The figure counts federal dollars for the whole bus and charger, not the cost above a
  diesel bus, and it leaves out diesel exhaust and health, which the programme also targets. A comparison with a
  published social cost of carbon needs a sourced value before it is written.

## R64d result (`results/revival/r64d_ny_check.json`; 2026-12-05; counts only)
The voucher file reproduces the notes' totals (409 buses in 67 names approved by 2025-12-31; 45 buses in 18 names
completed). Of 84 names on the list, 73 match exactly one New York district (25 of them 2022 applicants), 11 do
not match and are not assigned (among them New York City), none is ambiguous. The adoption dataset is the June 2026
edition, so it post-dates the cut-off by five months.

| Arm | Districts | Approved voucher | of which adoption data: non-federal bus / any bus | Completed voucher | of which: non-federal bus / any bus |
|---|---|---|---|---|---|
| Selected, prioritised | 20 | 3 | 0 / 3 | 0 | 0 / 0 |
| Selected, not prioritised | 2 | 0 | 0 / 0 | 0 | 0 / 0 |
| Not selected, prioritised | 48 | 4 | 0 / 1 | 1 | 0 / 0 |
| Not selected, not prioritised | 43 | 13 | 2 / 8 | 6 | 1 / 4 |

* **The adoption dataset misses state-funded buses in New York.** Of 7 non-selected applicant districts with a
  completed state voucher, it records a bus at any stage for 4 and a non-federal bus for 1. In the estimation
  group (prioritised applicants) that is 1 district of 48 non-selected with a completed state-funded bus and no
  record.
* **Size of the problem for the main result (my arithmetic, one state, small counts):** if the same share of
  non-selected districts were missed everywhere (1 in 48, about 2 points), the 76-point effect would fall to about
  74. New York has the largest state programme, so this is more likely above than below the national rate, but one
  state cannot establish that. The claim that few non-selected districts obtained a non-federal bus (5.2%) is the
  more exposed number: the dataset both misses such buses and records some under a federal source.
* 10 voucher rows are closed with no closing date and are not counted as completed. Counts of districts on the
  list are lower bounds because abbreviated names do not match.
* An independent re-creation and a row-level look at the missed districts are running; appended below when done.

## Independent re-creation of Step 3 (R64b), 2026-12-05
A second analyst rebuilt the tables from the raw files without opening the script or output (they had read the
headline numbers in this plan, which is a limit on independence).
* Sample reproduced exactly: 368 selected, 917 non-selected; 84.0% and 8.0% with a bus delivered or operating.
* With the recorded conventions, every difference and standard error matches to four decimals. Permutation
  p-values: enrolment 0.90 (same), poverty 0.47 against 0.46, locale 0.39 against 0.36 (different random draws).
* **With the analyst's own reasonable choices the locale result is weaker than I stated.** One pooled model with
  group interactions, all mixed awards classed with electric, and an F statistic give: enrolment thirds
  76.0 / 79.7 / 76.3 points (p = 0.66); poverty thirds 73.6 / 81.5 / 76.4 (p = 0.23); city / suburb / town / rural
  64.1 / 86.3 / 79.7 / 77.3 (p = 0.10), against the recorded 68.0 / 92.8 / 81.3 / 77.0 (p = 0.36).
  The plan said only "tested for equality", so neither version is the pre-specified one. **Corrected statement: no
  specification rejects equal effects at 5%; across specifications the city effect is the lowest (64–68 points),
  consistent with non-selected city districts obtaining buses anyway (18%).** "Uniform across locale" is
  withdrawn in favour of that sentence.
* Non-selected shares differ by under one point depending on whether all 917 or the estimation sample is used.
* Non-conversion among selected districts depends on the definition: the recorded one (no bus from the 2022 round
  among electric and mixed awards) is reproduced within 0.3 points; counting all selected districts and any source
  gives higher shares (city 21.1% against 11.8%), because it counts winners of non-electric awards. The recorded
  definition is the one that answers the question and is kept, with the definition stated wherever it is quoted.

## Step 6 (R65), added 2026-12-05 before any value is read: published benefits per federal dollar (MODELLED)
* **Why.** The cost per tonne above leaves out diesel exhaust, which is the programme's first stated purpose. A
  cost-per-tonne result alone would mislead.
* **Named sentence to be filled or refused:** "Each additional electric bus cost the federal government USD 462,000
  and, on the one published per-bus valuation, returns USD X in health and climate benefits; in [group], which
  received N% of the additional buses, USD Y."
* **Source.** The published per-bus health and climate valuation (Choma, Robinson and Nadeau, PNAS 2024, open
  access), read with verbatim quotes: per-bus health and climate benefits by replaced-bus model year and by county
  size class, its carbon price, discount rate and dollar year. Plus the federal social cost of carbon (agency
  final report) for a second valuation of the R64c tonnes.
* **Calculation, fixed now.**
  1. Federal dollars per additional bus from R54b (already computed).
  2. Additional buses by district group from the lottery (difference in buses per district × selected districts in
     the group), groups being those the published valuation distinguishes. The mapping from district to the
     published county class is by the district's county and the classification the paper names; if that
     classification cannot be obtained as a public file, the district locale (city, suburb, town, rural) is used
     and the mismatch stated.
  3. Published benefit per bus for the replaced-bus vintage nearest the programme's rule (model year 2010 or
     older), applied by group; the fleet-average value as a second case. No adjustment of the published values
     except a stated dollar-year note.
  4. Ratio of published benefit to federal dollars per additional bus, overall and by group, with the interval on
     dollars carried through.
* **Stop rule.** If the by-vintage and by-county-class values cannot be read with quotes from the paper or its
  supplement, only the fleet-average value (USD 84,200 per bus, already in the notes) is used and no group
  breakdown is claimed.
* **What this is not.** It is one study's valuation applied to lottery quantities; it is not an estimate of health
  effects from this programme.

## Independent re-creation of R64c and R64d, and what the row-level look found (2026-12-05)
* **R64c reproduces.** 130 cells compared (three cases and two grid cases, both service lengths, primary set and
  the 1.35 variant): largest difference 3.5e-7. Dollars per additional bus identical. Parameter file: 25 of 26 rows
  carry a quote that is in the notes; the exception is the 1.35 row already dropped. One location error in the
  notes (the 15-year service-life quote is attributed to the wrong item) and three values that are simple
  conversions of the quoted number.
* **R64d reproduces cell for cell** under the recorded matching rules. One sensitivity: two district names carry a
  place in brackets in the federal directory (Evans-Brant, Pine Valley). Matching them moves the non-selected
  prioritised arm from 4 to 6 districts with an approved voucher and from 1 to 3 with a completed one. Three
  further voucher names plainly belong to applicant districts and stay unassigned (Burnt Hills, Tarrytown, New
  York City with 125 approved buses).
* **Row-level look at the 9 applicant districts with a completed state voucher (wider matching):**
  * 3 have no bus of any kind in the adoption dataset and no row under another name, city or operator
    (Chenango Valley, Johnson City, Shenendehowa). These are true omissions.
  * 4 have buses recorded as "ordered" under the 2023 federal rebate round (Canajoharie, Ithaca, Sweet Home, Pine
    Valley), although the state lists their vouchers as completed by the end of 2025. The state voucher was stacked
    on a federal award, so the funding label is right, but **the status field lags: buses the state treats as
    completed are still "ordered" in the June 2026 edition.**
  * Evans-Brant counts as non-federal only through one bus with a generic funding label; Bethlehem's non-federal
    buses come from a different state programme.
  * 586 bus rows nationally have no valid district ID (327 awarded, 258 operating); 146 are in New York, 133 of
    them one New York City operator. None belongs to the three omitted districts.
* **Consequence for the headline, using numbers R54b already holds (no new estimate).** The recorded status
  understates deliveries most for later-round buses, which are mainly in the non-selected group. Two readings of
  the same data bracket the effect:
  * recorded as delivered or operating: 84.0% against 8.0%, **+76.2 points** (SE 3.3), +4.82 buses (SE 0.52);
  * every bus awarded, ordered, delivered or operating counted: 85.3% against 22.8%, **+62.9 points** (SE 3.4),
    +4.23 buses (SE 0.79).
  The effect on having an electric bus three years after the draw lies between about 63 and 76 points before
  allowing for omitted state-funded buses (about 2 points in New York's prioritised group). Dollars per additional
  bus are USD 462,000 on the first reading and 812.72 million / (365 × 4.232) = USD 526,000 on the second.
* **What the non-selected group shows (levels, not a lottery contrast):** 17.0% hold an award from a later federal
  round; 6.5% have a bus at any stage with no federal source on record. Districts that lost the draw obtained
  buses mainly by winning federal money later, not from state or local funds. Selected districts were 5.3 points
  less likely to hold a later-round award (SE 1.9; randomisation p = 0.03).
* **Wording that follows.** The comparison is winning the 2022 draw against losing it while later rounds stayed
  open. It is not a comparison with no federal programme. Both readings of the outcome go in the main table.

## R64e, specified 2026-12-05 before running: the effect by quarter (descriptive display of the same estimand)
For each quarter from 2022 Q4 to the last quarter the adoption dataset records, among prioritised applicants
(368 selected, 917 non-selected): the share of each arm with at least one electric bus (a) delivered or operating
by that quarter and (b) at any stage by that quarter, and the state-adjusted difference with its state-clustered
standard error, as in R54b. A bus is dated by the dataset's own stage dates; a bus with no date for a stage it has
reached is counted from the last recorded quarter only, and the number of such buses is reported by arm. No test
beyond the R54b difference each quarter; no new sample. If stage dates are missing for more than a quarter of the
buses in either arm, the series is reported as unusable and no figure is drawn.

## R65 amendment, 2026-12-05, after reading the published values and before any lottery quantity by county class
What could be read (`research_notes/School bus lottery inputs/benefit_values.md`; the supplement and datasets were
behind a browser check and were not opened):
* per bus, average 2017 fleet, health benefit by county class: 85,800 (large central metro), 43,200 (large fringe),
  39,600 (medium), 26,400 (small), 20,400 (micropolitan), 16,800 (non-core); climate 40,400 in every class; 2022
  dollars; health discounted at 3%, climate at 2% with the agency's social cost of CO2 (about USD 228–282 per tonne);
* per mile, by replaced-bus model year (2005, 2010, 2020, 2017 fleet) and the same six classes, base case and the
  paper's higher-toxicity sensitivity;
* per bus for model year 2005 in large central metro: 207,200;
* the paper's incremental lifetime cost of an electric over a diesel bus: USD 156,000;
* the health benefit covers ambient fine particles only, not children riding the bus;
* the classification is the national health-statistics urban–rural scheme, 2013 edition (file on disk).

The stop rule's condition is met for the 2017 fleet average (per bus, by class, quoted). For model years 2005 and
2010 the per-bus values by class are not printed, only the per-mile values. **Amendment, fixed now:**
1. Per-bus health benefit for model years 2005 and 2010 = published per-mile value × 156,214 miles, the median of
   the eight ratios of published per-bus to published per-mile values (seven for the 2017 fleet, one for model
   year 2005; range 152,727–158,400). Labelled "derived from published values". Climate 40,400 per bus throughout.
2. Vintage cases: model year 2010 and model year 2005 as the bracket for the programme's rule (replaced buses of
   2010 or older), and the 2017 fleet average. The paper's higher-toxicity values as a labelled sensitivity. No
   other case.
3. District to class: the district's county in the federal directory, joined to the 2013 scheme. Districts whose
   county cannot be joined are counted and left out.
4. Additional buses by class: within each of the six classes, mean buses delivered or operating among selected
   districts minus the mean among non-selected, times the number of selected districts (raw, not state-adjusted,
   because cells are small); the six are also shown rescaled to sum to the state-adjusted total (4.8157 × 365). The
   count of selected and non-selected districts per class is reported, and a four-group pooling (large metro;
   medium and small metro; micropolitan; non-core) as a check.
5. Outputs: published benefit per additional bus, overall (weighted by additional buses) and by class, for each
   vintage case; set against (a) federal dollars per additional bus (462,369; interval; and 526,000 on the
   any-stage reading) and (b) the paper's incremental cost of 156,000; share of additional buses and of the
   non-selected group's buses by class.
6. One stated mismatch, not adjusted: the paper assumes 14,084 miles a year where the programme's own figure is
   10,000; a single sensitivity scales the benefit by 10,000 / 14,084.

## R64e result (`results/revival/r64e_effect_by_quarter.json`, `.csv`; 2026-12-05; not yet independently re-created)
* Reproduces R54b exactly at the last quarter (2025 Q4) on both readings. Stage dates are quarters only.
* Missing dates: 22.8% of selected-arm buses and 7.3% of non-selected-arm buses lack a date for some stage they
  reached (mostly the ordering date), under the plan's one-quarter limit; for the delivered-or-operating series no
  selected-arm bus and 31 non-selected-arm buses are undated and count from the last quarter only. Two dating
  choices were the executor's, not the plan's: a bus is dated by the earlier of its delivered and operating
  quarters, and for the any-stage series by its earliest recorded stage.
* **Share of districts with an electric bus, selected / non-selected, and the state-adjusted difference (SE):**

  | Quarter | Delivered or operating | Difference | Any stage | Difference |
  |---|---|---|---|---|
  | 2022 Q4 (draw announced) | 3.0% / 2.6% | 0.4 (0.8) | 85.1% / 7.1% | 78.0 (3.1) |
  | 2023 Q2 | 16.0% / 4.8% | 11.7 (2.8) | 85.3% / 7.6% | 77.8 (3.2) |
  | 2023 Q4 | 56.5% / 6.0% | 50.3 (4.9) | 85.3% / 13.6% | 72.1 (3.4) |
  | 2024 Q2 | 78.5% / 6.5% | 72.2 (3.6) | 85.3% / 22.5% | 63.2 (3.4) |
  | 2024 Q4 | 83.2% / 6.8% | 76.5 (3.4) | 85.3% / 22.8% | 62.9 (3.4) |
  | 2025 Q4 | 84.0% / 8.0% | 76.2 (3.3) | 85.3% / 22.8% | 62.9 (3.4) |

* **What the series shows (my reading).**
  * At the draw the two groups had the same share with a bus in service (3.0% against 2.6%; difference 0.4 points,
    SE 0.8): balance on the outcome itself.
  * Selected districts went from 3% to 79% within six quarters of the draw. Non-selected districts gained 5 points
    in three years.
  * The non-selected group's awards arrive in two steps (2023 Q4 and 2024 Q2, the later federal rounds). None of
    that 15-point rise shows as delivered six quarters later, where the 2022 winners had reached 79% in the same
    time. Either the later rounds are converting far more slowly, or the status field is behind, or both; the New
    York check shows at least some of the second. The bracket of 63–76 points stands, and this series is why.

## R65 result (MODELLED; `results/revival/r65_published_benefit.json`, `r65_parameters.csv`; 2026-12-05; not yet independently re-created)
* County joined for all but 3 districts (one each in Alaska, American Samoa and Puerto Rico, not in the 2013
  scheme): 366 selected and 916 non-selected.
* **Where the lottery's additional buses went:**

  | County class | Selected / non-selected districts | Additional buses per selected district | Additional buses | Share |
  |---|---|---|---|---|
  | Large central metro | 19 / 77 | 14.2 | 270 | 15.0% |
  | Large fringe metro | 27 / 77 | 8.1 | 219 | 12.1% |
  | Medium metro | 52 / 137 | 7.1 | 367 | 20.3% |
  | Small metro | 51 / 102 | 4.8 | 244 | 13.5% |
  | Micropolitan | 91 / 217 | 3.4 | 311 | 17.2% |
  | Non-core (most rural) | 126 / 306 | 3.1 | 395 | 21.9% |

  Raw class differences sum to 1,807 against the state-adjusted 1,758 (factor 0.973). By contrast 46% of the
  non-selected group's own buses are in large central metro counties.
* **Published health-plus-climate benefit per additional bus, weighted by where the buses went (2022 dollars):**

  | Replaced bus | Overall | Large central metro | Non-core | Per federal dollar (462,369 per bus) | Overall minus the published extra cost of 156,000 |
  |---|---|---|---|---|---|
  | Model year 2010 (derived) | 51,249 | 68,519 | 44,774 | 0.11 | −104,751 |
  | Model year 2005 (derived) | 115,871 | 246,602 | 68,519 | 0.25 | −40,129 |
  | Average 2017 bus (published) | 77,276 | 126,200 | 57,200 | 0.17 | −78,724 |

  * Health alone, overall: 10,849; 75,471; 36,876. The climate term (40,400 per bus) is most of the benefit outside
    the model-year-2005 case.
  * Only model year 2005 in large central metro exceeds the published extra cost (ratio 1.58); it returns 0.53 per
    federal dollar.
  * The paper's higher-toxicity sensitivity, overall: 62,759; 256,302; 133,260. Scaling to the programme's 10,000
    miles a year: 36,388; 82,271; 54,868.
  * The derived value for model year 2005 in large central metro is 206,202 against the printed 207,200.
* **What it shows (my reading; one study's valuation applied to lottery quantities).** On the published base-case
  values, each additional bus returns 11 to 25 cents of health and climate benefit per federal dollar, and less
  than the published extra cost of an electric bus in every county class except old buses in the largest cities.
  About half (52.6%) of the additional buses went to small-metro, micropolitan and rural counties (39.1% to the
  last two), where the published health benefit per bus is a fifth to a third of the large-city value.
  (Corrected 2026-12-05: this line first said "three-fifths", which was my arithmetic slip.) The valuation covers ambient fine particles
  only and leaves out children's exposure on the bus, so it is a floor on health benefit in that respect; the
  replaced buses' true vintage (2010 or older) lies between the two derived cases or older.
* The federal figure is an outlay for the whole bus and charger, most of which is a transfer to districts; the
  comparison with the extra cost of 156,000 is the one that bears on whether the buses are worth their resources.

## Independent re-creation of R64e and R65 (2026-12-05)
* **R64e reproduces**: all eight columns over 13 quarters within 5e-5. The analyst had not seen the result. Dating
  the 31 undated non-selected buses at their previous dated stage instead of the last quarter changes the 2023 Q4
  and 2024 Q4 differences by 0.1–0.2 points and the last quarter not at all. Limit: the analyst reused the
  waitlist parser, so that parse is not independently rebuilt here (it was in the R54b re-creation).
* **R65 reproduces**: class counts, means, additional buses and shares identical; overall benefit per additional
  bus 51,249 / 115,871 / 77,276 against the same recorded values (largest difference USD 0.14). All published
  values used are quoted in the notes. On the 365-district sample the overall values are 51,032 / 114,227 / 76,660.
  The conversion from per-mile to per-bus is weakly pinned (the per-mile figures are printed to two significant
  digits; the eight ratios range 152,727–158,400).
* Figures: `figures/fig_lottery_by_quarter.png`, `figures/fig_lottery_benefit_by_county.png`
  (`scripts/revival/r64f_lottery_figures.py`).


## Desk review of the lottery package (fresh reviewer, 2026-12-05) and what I accept
**Verdict:** Article decline, about 10% chance of review; Analysis borderline, about 30%; Brief Communication about
20%. Reason given: a clean first stage on a delivery count, no sustainability outcome measured, benefits borrowed
from one modelling study.

**Errors and overstatements it found, checked against the files and accepted:**
1. "Three-fifths" of additional buses in small-town and rural counties is wrong: 52.6% (small metro, micropolitan,
   non-core) or 39.1% (last two). Corrected above and in the summary.
2. Priority status is assigned from different sources in the two arms (the May 2022 priority list for selected
   districts, the waitlist flag for non-selected). The reviewer's symmetric rerun gives 76.0–76.5 points. To be
   re-run under R66.
3. "Federal outlay per additional bus" is the award at selection, and includes about USD 75 million awarded to 43
   selected districts with no bus on record. It is not an outlay. The USD 526,000 figure nets out the non-selected
   group's later buses but not the federal money that paid for them; it is withdrawn.
4. "Non-selected districts obtained buses mainly through later federal rounds" is true only of buses on order. Of
   73 non-selected districts with a bus delivered, 48 have a bus with no federal source on record and 12 a
   later-round bus.
5. The 63-point reading is not a floor: in New York, 4 non-selected priority districts hold approved state vouchers
   and the adoption data show a bus at any stage for 1, which is about 6 points on that reading in that state.
6. "Alike at the draw" overstates a pre-specified balance test of p = 0.09 with 61 districts dropped for missing
   covariates.
7. "Winning did not displace state or local purchases" is a null on the worst-measured variable.
8. "Every result re-created" is wrong for R54c (no re-creation on record); one checker had seen headline numbers
   and one reused the waitlist parser.
9. "Plans committed before each step" is true by minutes on the same day; the bracket, the corrected locale wording
   and the vintage rule were written after seeing results and must be labelled so.
10. "In service" should read "recorded as delivered": the adoption data impute operation from delivery and estimate
    some stage dates; the inspector general counted 6% of recipients closed out by June 2024 and 71% by October 2025.
11. Benefits per federal dollar divide external benefits by a gross transfer; the mileage-consistent range
    (0.08–0.18) was in the plan and not in the summary.

**Design gaps it found, accepted:** the selectee list is after the agency's eligibility review and the waitlist is
before it; roughly 60 applications appear on neither list; the number of buses requested was never
balance-tested (reviewer's run: 5.99 against 5.65, p = 0.32); county shares have no uncertainty.

**Where I do not simply follow it.** It ranks the benefit calculation as the weakest leg and would drop it from the
headline. I agree it must not lead, but I keep it as a labelled second-order result: without it the paper says
nothing about whether the buses are worth having, and the reviewer's own first weakness is that no consequence is
shown. Its proposed framing (full subsidy, near-total additionality, incomplete take-up) is the stronger honest
one and I adopt it.

## R66, specified 2026-12-05 before running: repairs that need only files on disk
1. **Symmetric priority rule.** Re-estimate the two headline differences (delivered or operating; any stage; shares
   and buses) with priority assigned to both arms from (i) the May 2022 priority list and (ii) the agency's own flag
   on each list. Report N by arm under each.
2. **Balance on buses requested**, same estimator, with randomisation p.
3. **Applications on neither list.** Count them from the public totals in the notes; bound the delivered-or-operating
   effect assuming all were selected priority applicants with no bus.
4. **Cost, relabelled.** (a) award at selection per additional bus (as now, labelled); (b) the same with awards to
   selected districts that have no 2022-round bus at any stage removed from the numerator (labelled a proxy for
   funds not spent); (c) the inspector general's programme totals quoted beside them. The any-stage dollar figure is
   dropped.
5. **Uncertainty on the county shares and on benefit per additional bus**: 2,000 bootstrap draws of districts within
   state and arm; 2.5th and 97.5th percentiles.
6. **Vintage of the buses eligible for replacement** from the bus-level fleet file on disk: among diesel buses of
   model year 2010 or older in selected districts, the share of model year 2006 or older. Rule fixed now: a bus of
   2006 or older takes the published 2005 value, 2007–2010 the 2010 value (particulate filters became standard with
   the 2007 rule). If the file does not give model year by district for at least half of selected districts, report
   coverage only and keep the bracket.
7. **Outcome data against state records, by arm, counts only, in the New York format**, for each state file on disk
   that names districts (Massachusetts, Florida, California).
8. **R54c re-created** by the checker from raw files.
Nothing here changes the estimand. No result in this list can add a claim; each can only narrow, widen or relabel
an existing one.

## R66 result, items 1–5 (`results/revival/r66_lottery_repairs.json`; 2026-12-05; re-creation pending)
Baseline reproduced exactly before each repair.
1. **Priority rule.** The selectee list carries no priority flag, so the baseline took selected districts' status
   from the May 2022 priority list and non-selected districts' status from the waitlist's own column. The 391
   selectee rows reconcile as 365 in the estimation sample, 16 not on the May list, 6 without a unique district ID,
   3 in places with no non-selected district, 1 absent from the adoption data.
   * May 2022 list for both arms (368 / 889): delivered or operating **+76.0 points (SE 3.4)**, +4.76 buses (0.51);
     any stage +63.1 points (3.4), +4.27 buses (0.80).
   * Agency-side indicator for both arms (price per bus for selected, which is not in the plan and splits 16
     districts two ways): +76.5 points (382 / 917) or +79.7 points (366 / 917; this version drops 14 non-electric
     awards and is not comparable).
   The headline does not depend on the rule. The symmetric May-list version becomes the main specification.
2. **Buses requested** are balanced: 5.99 against 5.65; adjusted difference 0.42 (SE 0.42); p = 0.32, randomisation
   p = 0.27.
3. **Applications on neither list:** about 2,000 applications, 391 selectee rows, 1,546 waitlist rows, so about 63
   (13 to 113 if the total is 1,950 to 2,050). If all 63 were selected priority districts with no bus, the selected
   share falls from 84.0% to 71.7% and the raw difference from 76.0 to **63.7 points**.
4. **Cost, relabelled.** (a) Award at selection per additional bus: USD 462,369 (381,901–585,800). (b) Removing
   awards to the 56 selected districts with no bus from the round at any stage (USD 76.1 million): **USD 419,063
   (346,131–530,933)**, a proxy for money spent. (c) The inspector general's programme totals: USD 865 million for
   2,328 buses in 368 districts, USD 371,564 per funded bus.
5. **Uncertainty (2,000 bootstrap draws within state and arm).** Share of additional buses: large central metro
   15.0% (8.3–22.6); small metro, micropolitan and non-core together 52.6% (44.2–61.3); micropolitan and non-core
   39.1% (31.4–47.0). Published benefit per additional bus: 51,249 (49,847–52,801) for a 2010 bus; 115,871
   (105,341–127,630) for a 2005 bus; 77,276 (73,184–81,748) for the average 2017 bus. These intervals carry only the
   sampling of districts, not the uncertainty of the published values.
**Reading.** Two independent worst cases, the any-stage reading and the neither-list bound, each put the effect near
63 points; they are different problems and could compound, so "at least 63" is not claimed. The defensible statement
is 76 points as recorded, with each threat's size shown.

## R66 result, items 6–7 (`results/revival/r66b_vintage_and_state_records.json`; 2026-12-05)
6. **Vintage: the coverage rule is not met, so the 2005/2010 bracket stays.** The national fleet file (389,463
   buses, mostly inspected 2021–22) carries a model year for the buses of 162 of 368 selected districts (44%;
   blank in 11 states including California and Florida). The rule required half.
   * Coverage-only description, not used in any value: among diesel buses of model year 2010 or older in selected
     districts with data, 49.8% are 2006 or older (41.9% when districts are weighted by buses awarded); in
     non-selected districts 60.4%.
   * The executor also tried a broader year field I had not named (226 of 368 districts; partly chassis year, build
     date or a year decoded from the vehicle number). On it the mixed benefit would be USD 78,000–82,000 per
     additional bus. **That is recorded as exploratory and is not adopted**: the rule failed on the field the plan
     named, and switching fields after seeing the answer is the move the rule exists to stop. It may be specified
     as a new numbered design later.
7. **State records: only Florida supports a comparison, and it is uninformative.** The Florida inventory is dated
   June 2024, eighteen months before the adoption data's last quarter, and counts 80 electric buses in 67 districts.
   Among 26 applicant districts the inventory shows an electric bus in 3, all of which the adoption data also show;
   the adoption data show a delivered bus in 4 districts where the inventory shows none, which the date gap alone
   can explain. Massachusetts gives a state total only; the California files on disk are totals or not present.
   **New York remains the only validation of the non-selected group's buses.**

## Independent re-creation of R54c and R66 items 1–4 (2026-12-05)
A second analyst rebuilt both from raw files with an independently written waitlist parser (1,546 rows, 928 flagged
as priority, of which 900 are on the May 2022 list). They had seen the R54c headline in a section title.
* R54c: +76.97 points (SE 3.44) and +4.695 buses (SE 0.515), identical; selection shares 29.0% and 19.1%,
  identical; balance p = 0.131, identical; permutation p 0.55 against 0.54.
* R66: May-list rule 365 / 889 in states with both arms, +76.0 points (3.4), +4.76 buses (0.51), any stage +63.1
  (3.4): identical. Buses requested p = 0.317, identical. 63 applications on neither list, identical; the bound is
  63.5 points on 365 selected districts and 63.7 on 368; placing all 63 in one state instead of proportionally
  gives up to 68. Cost 462,371 and 419,065 against 462,369 and 419,063 (rounding of the divisor).
* Not independently rebuilt: the matching of selectee names to district IDs (re-created once under R54b and reused).
