# A national lottery for electric school buses: a large additional effect, incomplete take-up, and what random allocation cost

Working summary, regenerated 2026-12-05 from one table on one sample (`results/revival/r69_main_table.md`; key
given beside each number). Modelled quantities are marked. Record of plans, checks, two desk reviews and corrections:
`results/revival/R54_SCHOOL_BUS_LOTTERY_PLAN.md`, `R64_LOTTERY_PAPER_PLAN.md`, `R68_AWARD_RECORDS_PLAN.md`,
`R70_ALLOCATION_RULE_PLAN.md`.

## Summary (about 150 words)
Governments pay public bodies to replace diesel fleets, but whether the money changes what they buy is rarely
known. In 2022 the US Environmental Protection Agency allocated close to USD 1 billion for school buses by lottery
among about 2,000 applications (1,937 on the two published lists). Comparing 369 selected with 889 non-selected priority districts three years on,
84% of selected districts had an electric bus recorded as delivered against 8% of non-selected districts: 76
points, or 74 on the agency's own completion records. The two groups were alike at the draw (3.0% and 2.5%). One
in nine winners is no longer in the agency's award table, more often small districts. Each additional bus cost about USD 425,000 in
federal awards, and many awards sit exactly at the programme's per-bus cap. Where the buses went is consistent with
a random draw among priority applicants: filling the same applicants' requests from the largest cities downward
would carry about 1.6 times the published health benefit, and would serve fewer districts, none in the most rural
counties.

## Design
* Random assignment by the agency within state, priority status and application type. Main sample: districts on the
  agency's May 2022 priority list in both arms, with district IDs confirmed against the agency's award table (341 of
  341 name-matched IDs agree); 369 selected and 889 non-selected in the 47 states with both arms. Intention to
  treat: winners who withdrew stay winners.
* Outcomes: (i) electric buses by stage and funding source from the public adoption dataset (June 2026 edition,
  stages dated by quarter to 2025 Q4; operation is inferred from delivery and some dates are estimated);
  (ii) project status from the agency's award table (December 2026).
* Estimator: selected minus non-selected with state fixed effects, state-clustered standard errors, randomisation
  inference within state.
* Plans were committed before each step, by minutes, on one day. Fixed after seeing results, and labelled: the
  readings beyond the first two, the wording on locale, the bus-vintage rule, and the allocation-rule analysis
  (proposed by a reviewer who had tabulated a first version).
* Independent re-creation by a second analyst: the first two readings of result 1 on this sample; the other
  estimates on the earlier sample definition (368 selected, 917 non-selected), from which they differ by under one
  point. The consolidated table itself was produced by one analyst. Not re-created: the randomisation p-values of
  the award-table readings and the match to federal spending records. The matching of selectee names to district
  IDs was re-created once, then confirmed against official IDs.

## Results
1. **Effect on having an electric bus** (item 1). Selected / non-selected; difference in points (SE):

   | Reading | Selected | Non-selected | Difference |
   |---|---|---|---|
   | Recorded as delivered (adoption data) | 309 of 369 (83.7%) | 70 of 889 (7.9%) | 75.9 (3.3) |
   | Agency completion records added | 314 (85.1%) | 95 (10.7%) | 74.3 (3.1) |
   | Rebates funded but not closed out also counted | 315 (85.4%) | 112 (12.6%) | 72.6 (3.2) |
   | Any agency rebate project counted | 315 (85.4%) | 121 (13.6%) | 71.6 (3.2) |
   | Any stage under any programme | 314 (85.1%) | 198 (22.3%) | 63.0 (3.4) |

   Buses per district: +4.78 (SE 0.51) on the first reading, +4.30 (0.81) on the last. Randomisation p ≤ 0.001
   throughout (1,000 draws). On an earlier sample definition the effect within application type was 77.0 (3.4).
2. **At the draw** (item 6). Delivered: 11 of 369 (3.0%) against 22 of 889 (2.5%); difference 0.4 points (SE 0.8).
   Buses requested: 6.01 against 5.59 (clustered p = 0.28, randomisation p = 0.26). Joint covariate test: p = 0.08, randomisation p = 0.49, 34
   districts dropped for a missing covariate.
3. **Timing** (item 2). Selected districts with a delivered bus: 3.0% at the draw, 56.4% a year later, 78.3% after
   six quarters, 83.7% after three years. Non-selected: 2.5%, 5.9%, 6.4%, 7.9%.
4. **The non-selected group** (item 3). Of the 70 districts with a delivered bus, 45 have one with no federal source
   on record, 12 one from a later federal round, 12 one from another federal programme (categories overlap). A
   further 118 (13.3%) hold a later federal award with no delivery recorded in the adoption data. The agency lists
   70 non-selected districts with a 2023 rebate, 37 of them closed out; the adoption data show a delivered
   later-round bus for 6. The adoption data lag.
5. **Take-up** (item 4; R68). 42 of 369 selected districts (11.4%) are no longer in the agency's table: 19 of 126
   in the smallest third by enrolment, 16 of 120 in the middle, 7 of 119 in the largest; 32 of 259 rural, 4 of 37
   city. Of all 391 districts selected in 2022, 347 (88.7%) still hold an award; of the 555 the agency counted as
   selected in the 2023 round, 416 (75.0%) do (descriptive; the 2023 count includes later selections).
6. **Heterogeneity** (item 5). The effect on having a bus does not differ detectably by enrolment third (p = 0.81)
   or locale (p = 0.18): city 58 (SE 13), suburb 90 (7), town 78 (6), rural 77 (4). Buses per district do differ (p = 0.001 by
   enrolment third, 0.006 by locale), as district size does.
7. **Cost** (items 7, 8). Federal award per additional delivered bus, on the agency's current awards: **USD 425,000
   (351,000–538,000)**. Upper figures: award at selection 468,000; net obligations in federal spending records
   463,000 (97.8% of winners matched; amounts paid out are not published in usable form). In the agency's table the
   most common award per bus is exactly USD 395,000 in 2022 (37% of projects), the programme maximum for a large
   electric bus with charger, and exactly USD 345,000 for priority districts in 2023 (60%), the maximum after it
   was lowered.

## MODELLED: what the buses are worth and what the allocation rule cost
One published valuation (outdoor air pollution and climate; county-class averages) applied to lottery and
applicant quantities. Not an estimate of health effects.
* Published health-plus-climate benefit per additional bus, weighted by where the lottery's additional buses went:
  USD 51,000 if the bus replaced was a 2010 model, 116,000 if a 2005 model, against a published extra lifetime cost
  of USD 156,000 (`r65_published_benefit.json`; computed on the earlier 368 / 917 sample). The vintage of the buses
  scrapped could not be established on the field named in advance (model year on file for 44% of selected
  districts; bar 50%); a broader year field found afterwards covers 61% and would give about USD 78,000–82,000,
  recorded as exploratory and not adopted.
* Tailpipe-and-grid CO2 avoided: 7.0 t per bus-year in the central case (3.9–15.2) (`r64c_carbon_cost.json`).
* **Allocation** (`r70_allocation_rule.json`; re-created independently). 1,930 applications asked for 10,820
  electric buses; 2,333 were awarded. The same 2,333 buses under other rules, published health benefit per bus for
  the average 2017 bus:

  | Rule | To large central metro | To the most rural counties | Health benefit per bus | Ratio |
  |---|---|---|---|---|
  | As run | 17.9% | 21.8% | 38,300 | 1 |
  | Proportional among priority applicants | 15.0% | 22.6% | 36,700 | 0.96 |
  | Proportional among all applicants | 22.2% | 15.5% | 43,000 | 1.12 |
  | Priority applicants, largest cities first | 44.1% | 0% | 61,100 | 1.60 |

  * **Levels, not only ratios.** Even under the ranked rule that keeps every bus in priority districts, published
    health plus climate benefit is about USD 101,500 per bus (61,100 + 40,400), below the published extra cost of an
    electric bus (156,000) and a quarter of the federal award per additional bus (425,000). As run it is about
    78,700.
  * Ranking all applicants with no priority rule (every bus to large central metro counties, 43% to priority
    districts) would give 2.24 times; it is in the result file as an outer limit and is not a rule any agency would
    run.
  * The allocation as run is consistent with a random draw among priority applicants: in 2,000 simulated draws
    95% give a per-bus benefit between 33,700 and 39,700, and 14.5% are at or above the realised 38,300.
  * Ranking within priority applicants gives 1.60 times the as-run health benefit; 1.60–1.79 across bus vintages,
    the treatment of mixed awards and the source of the priority flag; 1.83 on the valuation's higher-toxicity
    values; 1.29 when the climate benefit, which is the same for every bus, is added. Adjusted for the lottery's
    additional delivered buses per bus awarded it is 1.67 on the main sample (1.68, interval 1.58–1.77, on the
    earlier sample); that adjustment does not differ clearly by county class (0.73–1.05).
  * Its cost: about 259 priority districts served instead of 358; 263 of the priority districts selected as run, all
    in small-metro, micropolitan and the most rural counties, would receive nothing. 79% of its buses go to
    districts flagged high-need and 15% to districts flagged rural (flags overlap).
  * Dropping the priority rule altogether gains 12% and lowers the priority share from 93% to 63% (99% and about 66%
    if self-certified districts are counted as priority).
  * Limits: the other rules are expectations with the number of buses held fixed, not dollars, and without the
    state constraint; each application was capped at 25 buses (51 applications from the largest cities are at the
    cap); the valuation's district-level range is very wide (it reports about USD 503,000 for one district and
    below zero for another) and it leaves out exposure on the bus, which it says matters most in rural areas;
    districts would apply differently under another rule.

## Second round: the 2023 lottery (added 2026-12-06; `results/revival/R81_LOTTERY_2023_AS_DRAWN_PLAN.md`, `R82_LOTTERY_2023_ESTIMATION_PLAN.md`, `r82_lottery_2023.json`; re-created independently)
* **Selection as drawn** was rebuilt from the agency's 49 state news releases of May 2024: 533 announced districts
  against the agency's "approximately 530"; 514 matched to a district ID.
* **Comparison:** districts on the agency's September 2023 priority list, selected against waitlisted, within state
  and electric-only application, excluding holders of a 2022 award: 109 selected, 145 waitlisted, 32 states.
  Balanced at the draw (joint randomisation p = 0.48).
* **Result (intention to treat):**

  | Reading | Selected | Waitlisted | Difference |
  |---|---|---|---|
  | Adoption data alone, delivered since the draw | 7 of 109 (6.4%) | 5 of 145 (3.4%) | 4.0 points (SE 3.7) |
  | Adoption data or agency close-out | 40 of 109 (36.7%) | 8 of 145 (5.5%) | **31.0 points (SE 5.1)**; randomisation p = 0.0005 |
  | Agency table only, closed out | 36 of 108 (33.3%) | 4 of 141 (2.8%) | 30.4 points (SE 4.6) |

* The adoption data record later-round deliveries late (40 districts closed out by the agency, 7 recorded), which
  is why two readings were fixed in advance.
* **Process, not a lottery contrast:** 57% of selected priority districts are funded or closed out; 23% are no
  longer in the agency's table (41% of standard-rate districts), against 11% in the 2022 round.
* **Not claimed:** any effect of the lower subsidy rate (the standard-rate waitlist is 68 districts, half of them in
  one state); a pooled estimate; that 31 and 76 points are the same quantity at the same horizon. The 2023 round
  ran through the programme's disruption in 2025.
* Caveats: selected applications were screened after the draw and waitlisted ones were not; 8 waitlisted districts
  in the sample were selected later and stay in the comparison arm; 38 selected priority districts were left out
  because their application type cannot be read from the release; four states have no release; the waitlist was
  recovered from a public web archive after the agency removed it.

## What is and is not claimed
* Claimed: the causal effect of winning the 2022 draw on electric buses delivered, relative to losing it while
  later federal rounds stayed open; who left the programme; federal awards per additional bus.
* Modelled and labelled: tonnes, benefit per bus, the allocation comparison.
* Not claimed: any measured health, attendance or air-quality effect; the effect relative to no federal programme;
  that funding was full (many awards sit exactly at the cap, and price above the rebate is a stated reason for
  withdrawal); that winning did or did not displace state or local purchases.

## Threats, with sizes
* **Outcome measured from two kinds of source.** Winners' buses are well recorded (among 365 selected districts on
  the earlier sample, the agency's table and the adoption data disagree on delivery for 4). Non-selected districts' rebate-round buses are bounded by the
  agency's table (71.6–74.3 points). Their buses under the 2023 grant round, other federal programmes and state
  programmes rest on the adoption data, which lag and omit some (New York: three applicant districts with completed
  state-funded buses and no record). If every bus at any stage were delivered the effect is 63.0.
* **Applications on neither list:** about 63 of roughly 2,000; if all were bus-less winners the effect is about 64
  (earlier sample).
* These could compound; no floor is claimed.
* **Two rounds, of unequal weight.** The 2023 round was rebuilt as drawn from state releases and estimated for
  priority districts (see the section above); its sample is a third of the 2022 one and its horizon shorter.
* **No measured consequence.** District absenteeism is published only to 2022–23; test scores cannot detect an
  effect of the expected size (`R55_SCHOOL_BUS_DOWNSTREAM_PLAN.md`).
* **Scope.** One country, one programme, one vehicle type. All sources public; no confidential data.

## Desk reviews (three fresh reviewers, 2026-12-05)
| Review | Article | Analysis | Brief Communication |
|---|---|---|---|
| First (before the award table) | about 10% | about 30% | about 20% |
| Second (with the award table) | about 5% | about 15% | about 25% |
| Third (this package, with the allocation analysis) | about 5% | about 20% | about 20% |

All three: a clean randomised result on a delivery count with no measured consequence is not an Article here. The
third rates the allocation analysis as worth about five points for an Analysis and as a liability if it leads,
because its 1.6 rests on six county-class averages from one outside study. It names Environmental Research
Letters, Transportation Research Part D and Energy Policy as journals where the package as it stands would more
likely than not be sent to review.

## Samples behind the figures
The by-quarter figure and the award per additional bus are on the main sample. The shares of additional buses by
county class and the benefit values in the second figure are on the earlier sample (368 / 917).

## Prior work
Lotteries under a predecessor programme (2012–2017, no electric buses) were used to study attendance and test
scores (Pedde et al., Nature Sustainability 2023; JAMA Network Open 2024). Searches on 2026-12-05 found no study
using the 2022–2024 lotteries as random assignment (`research_notes/School bus lottery prior work/notes.md`); some
indexes could not be searched. Observational work on the 2022 round exists (Osia et al. 2025).
