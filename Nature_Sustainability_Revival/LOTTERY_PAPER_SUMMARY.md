# A national lottery shows what full public funding of electric school buses delivers

Working summary for desk review, 2026-12-05. **Under repair after desk review (see the end of
`results/revival/R64_LOTTERY_PAPER_PLAN.md`); several statements below are being corrected.** Every number is in `results/revival/` (files named below). Modelled
quantities are marked. Plans were committed before each step (`results/revival/R54_SCHOOL_BUS_LOTTERY_PLAN.md`,
`R64_LOTTERY_PAPER_PLAN.md`).

## Summary (about 150 words)
Governments are paying public bodies to replace diesel fleets, but whether the money changes what they buy is
rarely known. In 2022 the US Environmental Protection Agency allocated close to USD 1 billion for school buses by
lottery among about 2,000 applicant districts. We compare 368 selected with 917 non-selected high-priority
districts. Three years on, 84% of selected districts had an electric bus in service against 8% of non-selected
districts; counting buses still on order, 85% against 23%. Selected and non-selected districts were alike at the
draw. Non-selected districts that obtained buses did so mainly through later federal rounds, not state or local
money. Each additional bus cost the federal government about USD 460,000–530,000. Using published valuations, the
additional buses return 11–25 cents of health and climate benefit per federal dollar, because about half of them
went to small-city and rural counties where few people breathe the exhaust. One in six of the smallest winning
districts had no bus from the round three years on.

## Design
* Random assignment by the agency: applications ordered by random number, selected within state, priority status
  and funding pool. Sample: priority applicants (99% of selectees), 368 selected and 917 non-selected, matched to
  federal district IDs by exact crosswalk. Intention to treat: withdrawn winners stay winners.
* Outcome: district-level electric bus counts by stage (awarded, ordered, delivered, operating) and funding source,
  from the public adoption dataset (June 2026 edition, stages dated to 2025 Q4).
* Estimator: selected minus non-selected with state fixed effects, state-clustered standard errors, and
  randomisation inference permuting selection within state. Repeated within funding pool.
* Every result below was re-created by a second analyst from the raw files or the published values.

## Results
1. **The effect on buses** (`r54b_school_bus_itt.json`, `r54c_school_bus_pool.json`, `r64e_effect_by_quarter.csv`).
   * In service: 84.0% against 8.0%; +76.2 points (SE 3.3); +4.82 buses per district (SE 0.52). Within funding
     pool: +77.0 points (SE 3.4).
   * Any stage: 85.3% against 22.8%; +62.9 points (SE 3.4); +4.23 buses (SE 0.79).
   * At the draw: 3.0% against 2.6% in service (difference 0.4 points, SE 0.8). Covariate balance p = 0.09
     (randomisation p = 0.52); within pool p = 0.13.
   * Winners rose from 3% to 79% in six quarters. Median 12 months from selection to first delivery.
2. **What non-selected districts did.** 17.0% hold an award from a later federal round; 6.5% have a bus at any stage
   with no federal source on record; the share with a non-federal bus in service does not differ by lottery outcome
   (−1.6 points, SE 1.3). Winning did not displace state or local purchases, and losing did not prompt them.
3. **Who failed to convert** (`r64b_school_bus_conversion.json`). 13% of electric awards produced no bus. Among
   winners, 16.8% of the smallest third of districts had no bus from the round against 6.2% of the largest; rural
   14.9%. Agency reports attribute 76% of withdrawals to a school-board vote, citing price above the rebate, utility
   work and range. The effect on having a bus does not differ detectably by size, poverty or locale (no
   specification rejects at 5%); it is lowest in cities (64–68 points), where 18% of non-selected districts
   obtained buses anyway.
4. **Cost** (`r64c_carbon_cost.json`, MODELLED). Federal outlay per additional bus in service: USD 462,000
   (382,000–586,000); 526,000 on the any-stage reading. Tailpipe-and-grid CO2 avoided: 7.0 t per bus-year in the
   central case (3.9–15.2 across pre-fixed cases); USD 4,400 per tonne over 15 years (2,000–7,900), USD 13,200 over
   the five years the programme requires. On the most carbon-intensive grid region the saving is zero or negative
   at metered energy use.
5. **Benefits against cost, by place** (`r65_published_benefit.json`, MODELLED from one published valuation).
   15% of additional buses went to large central metro counties; 39% to micropolitan and rural counties. Published
   health-plus-climate benefit per additional bus, weighted by where the buses went: USD 51,000 if the bus replaced
   was a 2010 model, 116,000 if a 2005 model, 77,000 for the average 2017 bus; that is 0.11–0.25 per federal dollar,
   and below the published extra lifetime cost of an electric bus (USD 156,000) everywhere except old buses in the
   largest cities (247,000).

## What is and is not claimed
* Claimed: the causal effect of winning the 2022 draw on electric buses in service, relative to losing it while
  later federal rounds stayed open; its bracket; who failed to convert; the federal outlay per additional bus.
* Modelled, not estimated: tonnes, dollars per tonne, benefits per dollar. No health, attendance or air-quality
  outcome is measured.
* Not claimed: the effect relative to no federal programme; anything about children's exposure on the bus, which
  the published valuation leaves out.

## Known weaknesses
* **Outcome data.** The adoption dataset is compiled from announcements and programme records. A check against New
  York's state voucher list (`r64d_ny_check.json`) found three applicant districts with completed state-funded
  buses and no record, and four whose later-round buses are still "ordered" although the state lists them as
  completed. The bracket (63–76 points) covers the second problem; the first is about 2 points in New York's
  priority group and is unmeasured elsewhere.
* **One round.** The 2023 round was also drawn by lottery; its selectee list is published only through an
  interactive table and has not been obtained. The 2024 round was cancelled.
* **Valuation.** Benefits rest on one published study and on values we derived from its per-mile figures for 2005
  and 2010 buses; the vintage of the buses actually scrapped (2010 or older) is not in the data.
* **Scope.** One country, one programme, one vehicle type; the federal government paid up to the full price of the
  bus, so this is the top of the subsidy range.
* No human research assistance or administrative microdata were used; all sources are public.

## Prior work
Earlier lotteries under a predecessor programme (2012–2017, no electric buses) were used to study attendance and
test scores (Pedde et al., Nature Sustainability 2023; JAMA Network Open 2024). A search on 2026-12-05 found no
study using the 2022–2024 lotteries as random assignment (`research_notes/School bus lottery prior work/notes.md`);
some indexes could not be searched. Observational work on the 2022 round exists (Osia et al. 2025).
