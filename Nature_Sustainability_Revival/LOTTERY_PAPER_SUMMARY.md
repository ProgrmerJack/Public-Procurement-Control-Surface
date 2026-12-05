# Full public funding, near-total additionality, incomplete take-up: a national lottery for electric school buses

Working summary, revised 2026-12-05 after a desk review (recorded at the end of
`results/revival/R64_LOTTERY_PAPER_PLAN.md`) and after the agency's award table and federal spending records were
added (`results/revival/R68_AWARD_RECORDS_PLAN.md`). Every number is in `results/revival/` (files named below). Modelled
quantities are marked. Plans and results are in `results/revival/R54_SCHOOL_BUS_LOTTERY_PLAN.md` and
`R64_LOTTERY_PAPER_PLAN.md`.

## Summary (about 150 words)
Governments pay public bodies to replace diesel fleets, but whether the money changes what they buy is rarely
known. In 2022 the US Environmental Protection Agency allocated close to USD 1 billion for school buses by lottery
among about 2,000 applications. We compare 368 selected with 889 non-selected priority districts. Three years on,
84% of selected districts had an electric bus recorded as delivered against 8% of non-selected districts, a
difference of 76 points; on the agency's own completion records, 74 points. Before the draw the two groups had the same share (3%). Without the award almost nothing
arrived: non-selected districts rose from 3% to 8% in three years, although one in six holds a later federal award
not yet recorded as delivered. Take-up was incomplete: one in eight electric awards produced no bus, and one in six
of the smallest winning districts had none. Each additional bus cost about USD 420,000 in federal awards. About half
of the additional buses went to small-city and rural counties.

## Design
* Random assignment by the agency: applications ordered by random number and selected within state, priority status
  and application type. Sample: districts on the agency's May 2022 priority list, in both arms. Selected districts
  are matched to federal district IDs by exact crosswalk. Intention to treat: withdrawn winners stay winners.
* District IDs: the agency's award table carries official IDs; all 341 name-matched IDs agree with it, and it
  resolves five of six selectees left unassigned (`r68_award_records.json`).
* Outcome: district electric bus counts by stage (awarded, ordered, delivered, operating) and funding source, from
  the public adoption dataset (June 2026 edition, stages dated by quarter to 2025 Q4). "Delivered" below means
  recorded as delivered or operating; the dataset infers operation from delivery and estimates some dates.
* Estimator: selected minus non-selected with state fixed effects, state-clustered standard errors and
  randomisation inference permuting selection within state; repeated within application type.
* Plans were written and committed before each step, on the same day. Three items were fixed after seeing results
  and are labelled so where they appear: the two-reading bracket, the wording on locale, and the rule for bus
  vintage.
* Every result was re-created by a second analyst from the raw files, the latest with an independently written
  parser of the waitlist. Limits: two of the analysts had seen one headline number beforehand; the matching of
  selectee names to district IDs was re-created once and reused afterwards.

## Results
1. **The effect on buses** (`r54b_school_bus_itt.json`, `r54c_school_bus_pool.json`, `r66_lottery_repairs.json`,
   `r64e_effect_by_quarter.csv`).
   * Recorded as delivered: 84.0% against 8.0%. One priority rule for both arms: +76.0 points (SE 3.4), +4.76 buses
     per district (SE 0.51). Baseline rule: +76.2 (3.3), +4.82 (0.52). Within application type: +77.0 (3.4).
   * **On the agency's completion records** (a bus recorded as delivered, or a rebate project the agency lists as
     closed out, either round): 85.2% against 10.7%; **+74.5 points (SE 3.1)**. Counting rebates funded but not yet
     closed out as delivered: +72.4 (3.2); counting every rebate project: +71.4 (3.2). The last two were added after
     seeing the first.
   * Any stage, counting every bus awarded or ordered under any programme: 85.3% against 22.8%; +63.1 points
     (SE 3.4), +4.27 buses (0.80).
   * At the draw: 3.0% against 2.6% delivered (difference 0.4 points, SE 0.8). Buses requested: 5.99 against 5.65
     (p = 0.32). The pre-specified joint covariate test gives p = 0.09 (randomisation p = 0.52), with 61 districts
     dropped for missing covariates; within application type p = 0.13.
   * Selected districts rose from 3% to 79% in six quarters. Median 12 months from selection to first delivery.
2. **Without the award.** Non-selected districts with a delivered bus rose from 2.6% to 8.0% in three years. Of the
   73 that have one, 48 have a bus with no federal source on record and 12 a bus from a later federal round. A
   further 15% of non-selected districts hold a later-round federal award with no delivery recorded in the adoption
   data; the agency lists 37 of the 70 with a 2023 rebate as closed out, where the adoption data show 6 delivered.
3. **Incomplete take-up** (`r64b_school_bus_conversion.json`, `r68_award_records.json`). 44 of the 391 districts
   selected in 2022 (11.3%) no longer hold an award; all 42 of them in the sample are districts with no bus. Of 555
   districts the agency counted as selected in the 2023 round, 416 (75%) still hold one (descriptive; the 2023
   count's definition is not fully stated). 13% of electric awards in 2022 produced no bus. Among
   winners, 16.8% of the smallest third of districts had no bus from the round against 6.2% of the largest; rural
   14.9%. Agency reports attribute 76% of withdrawals to a school-board vote, citing price above the rebate, utility
   work and range. The effect does not differ detectably by size, poverty or locale (no specification rejects at
   5%); it is lowest in cities (64–68 points), where 18% of non-selected districts obtained buses anyway.
4. **Cost** (`r68_award_records.json`, `r66_lottery_repairs.json`). On the agency's current awards: **USD 419,000
   per additional delivered bus (346,000–531,000)**. Upper figures: award at selection USD 462,000; net federal
   obligations USD 458,000 (97.8% of winners matched to a spending record). Amounts paid out are not published in
   usable form. The inspector general's totals give USD 372,000 per funded bus.
5. **Where the buses went** (`r65_published_benefit.json`, `r66_lottery_repairs.json`). Large central metro counties
   received 15% of the additional buses (8–23); small-metro, micropolitan and rural counties 53% (44–61).

## Second-order, MODELLED (not estimated; one published valuation and stated engineering values)
* Tailpipe-and-grid CO2 avoided: 7.0 t per bus-year in the central case (3.9–15.2 across cases fixed in advance);
  zero or negative on the most carbon-intensive grid region at metered energy use (`r64c_carbon_cost.json`).
* Published health-plus-climate benefit per additional bus, weighted by where the buses went: USD 51,000 if the bus
  replaced was a 2010 model and 116,000 if a 2005 model (77,000 for the average 2017 bus), against a published extra
  lifetime cost of USD 156,000 for an electric bus. With the programme's own mileage the values are 36,000 and
  82,000. Only old buses in the largest cities exceed the extra cost (247,000). The valuation covers outdoor air
  pollution, not children's exposure on the bus. The vintage of the buses actually scrapped could not be
  established (model year is on file for 44% of selected districts, below the half required in advance).

## What is and is not claimed
* Claimed: the causal effect of winning the 2022 draw on electric buses recorded as delivered, relative to losing it
  while later federal rounds stayed open; who failed to convert; awards per additional bus; where the additional
  buses went.
* Not claimed: any health, attendance or air-quality effect; the effect relative to no federal programme; that
  winning did or did not displace state or local purchases (the estimate is a null on the worst-measured variable:
  −1.6 points, SE 1.3).

## Threats, with sizes
* **Stage lag.** The adoption data record later-round buses late. The agency's table bounds this for the rebate
  rounds (71–74 points). It does not cover the 2023 grant round or other programmes; if every bus awarded or
  ordered under those were delivered, the effect is 63 points.
* **Omitted buses.** In New York, three applicant districts with completed state-funded buses have no record, and
  the adoption data show a bus for 1 of 4 non-selected priority districts with an approved state voucher. No other
  state record on disk can test this (Florida's is eighteen months older; others are totals).
* **Applications on neither list.** About 63 of roughly 2,000 applications are on neither the selectee list nor
  the waitlist; the selectee list is after the agency's eligibility review. If all 63 were selected and bus-less,
  the effect is 64 points.
* These are separate problems and could compound; no floor is claimed.
* **One round.** The 2023 round was also drawn by lottery, but the agency's table lists current awards only:
  roughly a quarter of the districts selected in 2023 are no longer in it, and who they were is not public. The
  2023 lottery cannot be analysed as drawn. The 2024 round was cancelled.
* **Scope.** One country, one programme, one vehicle type, at the top of the subsidy range.
* All sources are public; no human research assistance or confidential data were used.

## Desk review, 2026-12-05 (fresh reviewer, on the version before these repairs)
Article: decline, about 10% chance of being sent to review. Analysis: borderline, about 30%. Brief Communication:
about 20%. Reason: a clean result on a delivery count with no sustainability outcome measured. It named the
agency's award table as the item most likely to raise that; the table has since been used (IDs, withdrawals,
dollars and completion records for 2022), but it does not yield a second round.
A downstream outcome was gated earlier (`R55_SCHOOL_BUS_DOWNSTREAM_PLAN.md`): district absenteeism is published
only to 2022–23, and test scores cannot detect an effect of the expected size.

## Prior work
Lotteries under a predecessor programme (2012–2017, no electric buses) were used to study attendance and test
scores (Pedde et al., Nature Sustainability 2023; JAMA Network Open 2024). A search on 2026-12-05 found no study
using the 2022–2024 lotteries as random assignment (`research_notes/School bus lottery prior work/notes.md`); some
indexes could not be searched. Observational work on the 2022 round exists (Osia et al. 2025).
