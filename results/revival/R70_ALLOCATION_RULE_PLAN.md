# R70: what the allocation rule cost (plan written and committed 2026-12-05 before the specified run; MODELLED)

## Where this comes from, stated plainly
A desk reviewer proposed it and tabulated a first version in one unverified pass: published health benefit per
awarded bus of about 38,300 as allocated, 43,000 under a lottery proportional to requests, 85,800 if ranked by
benefit. I have seen those numbers. This plan is therefore not blind. The quantities are accounting on published
values and applicant lists, not estimates tested against a null; what can still be bent is the choice of rules,
values and adjustments, so those are fixed here.

## Question
Among the districts that applied in 2022, how much published health and climate benefit did the buses bring as
allocated, against what the same number of buses would bring under other rules for choosing among the same
applicants? And what does each rule do to the share going to priority districts?

## Named sentence
"The same number of buses allocated by [rule] among the districts that applied would carry X times the published
health benefit of the allocation as run; keeping the priority rule and ranking within it, Y times; the share of
buses going to priority districts would be Z%."

## Inputs (all on disk)
* Applicants: the October 2022 selectee list (391) and waitlist (1,546), with electric buses awarded or requested,
  priority status (May 2022 list) and district ID; county class from the 2013 urban–rural scheme.
* Published values (`r65_parameters.csv`): health benefit per bus by county class for the average 2017 bus
  (published per bus); for 2005 and 2010 buses derived as in R65; climate 40,400 per bus in every class.
* Lottery quantities by county class from R65/R66: additional delivered buses per bus awarded.

## Rules compared (fixed now)
1. **As run:** electric buses awarded to selectees, by county class.
2. **Plain lottery:** the same number of buses spread in proportion to electric buses requested by all applicants.
3. **Benefit-ranked:** requests filled from the county class with the highest published health benefit per bus
   downward until the same number of buses is reached; within the marginal class, in proportion to requests.
4. **Priority kept, ranked within it:** as rule 3 but among priority applicants only.
5. **As run, by priority only:** rule 2 among priority applicants only (what the priority rule alone does, without
   state and pool constraints).

## Outputs
* Buses and share by county class under each rule; share to priority districts; number of districts served.
* Published health benefit per bus, and health plus climate, under each rule: 2017-average values (main), 2005 and
  2010 derived values, and the paper's higher-toxicity values (sensitivity).
* **Adjusted for additionality:** each class's buses multiplied by the lottery's additional delivered buses per bus
  awarded in that class (with the bootstrap interval from R66's resampling), because buses sent where districts
  obtain them anyway add less. If a class's interval for that ratio spans more than 0.5 to 1.5, the adjusted figure
  for rules that shift buses into that class is reported with that interval and flagged as not informative.
* Ratio of each rule to rule 1, with intervals where they exist.

## Limits fixed in advance
* Requests were capped per applicant, so demand from large districts is truncated; rules 3 and 4 are therefore
  constrained by requests as made.
* Districts would apply differently under another rule; this is the applicant pool as it was.
* County-class values are averages; within-class differences are ignored.
* The priority rule has purposes the valuation does not count (poverty, rurality, tribal status). The share going
  to priority districts is reported beside every benefit figure and no rule is called better.
* One published valuation; outdoor air pollution and climate only.

## What would change my mind
If the additionality-adjusted ratio of rule 3 to rule 1 has an interval including 1, the claim is limited to
benefit per awarded bus and the adjusted version is reported as inconclusive.

## Result (MODELLED; `results/revival/r70_allocation_rule.json`; 2026-12-05; re-creation pending)
1,930 of 1,937 applications could be placed in a county class (7 left out). They asked for 10,820 electric buses;
2,333 were awarded to 374 districts. The programme capped each application at 25 buses; 144 applications are at the
cap, 51 of them in large central metro counties.

**Who applied and who was selected (applications / electric buses requested / selection rate by bus):**

| County class | Priority applicants | Non-priority applicants |
|---|---|---|
| Large central metro | 84 / 1,030 / 31% | 162 / 1,371 / 8% |
| Large fringe metro | 103 / 724 / 29% | 185 / 1,168 / 0.3% |
| Medium metro | 182 / 1,474 / 30% | 141 / 792 / 6% |
| Small metro | 151 / 833 / 40% | 71 / 334 / 0.3% |
| Micropolitan | 307 / 1,239 / 29% | 66 / 182 / 4% |
| Non-core (most rural) | 441 / 1,551 / 32% | 37 / 122 / 7% |

**The same 2,333 buses under each rule (published health benefit per bus, average 2017 bus):**

| Rule | To large central metro | To non-core | To priority districts | Health benefit per bus | Ratio to as-run |
|---|---|---|---|---|---|
| 1. As run | 17.9% | 21.8% | 92.5% | 38,302 | 1 |
| 2. Plain lottery over all requests | 22.2% | 15.5% | 63.3% | 43,011 | 1.12 |
| 3. Ranked by published benefit | 100% | 0% | 42.9% | 85,800 | 2.24 |
| 4. Priority kept, ranked within it | 44.2% | 0% | 100% | 61,114 | 1.60 |
| 5. Priority only, proportional | 15.0% | 22.6% | 100% | 36,687 | 0.96 |

* With climate added (40,400 per bus everywhere) rule 3 is 1.60 times rule 1. Across vintage and toxicity cases the
  rule 3 ratio runs from 1.33 to 3.09.
* **Additional delivered buses per bus awarded, from the lottery, by class:** large central 0.90 (0.69–1.08); large
  fringe 1.05 (0.86–1.21); medium 0.83 (0.65–0.99); small 0.73 (0.56–0.88); micropolitan 0.88 (0.77–0.96); non-core
  0.84 (0.74–0.93). No class is flagged as uninformative, and no class differs clearly from the others.
* **Adjusted for additionality:** rule 3 is 2.31 times rule 1 (1.93–2.58); rule 4 is 1.68 times (1.58–1.77). The
  intervals carry the lottery's sampling only. The rule 3 interval excludes 1 in every case.
* The first two rows reproduce the reviewer's rough figures (38,300; 43,000; 85,800).

**Reading (mine).**
* The priority rule is not what cost the health benefit. A plain lottery with no priority would have carried only
  12% more, and would have sent 63% of buses to priority districts instead of 93%.
* The loss comes from drawing at random among priority applicants. Keeping every bus in priority districts and
  filling requests from the largest cities downward would have carried 1.6 times the published health benefit
  (1.7 after the additionality adjustment). Priority applicants in large central metro counties alone asked for
  1,030 electric buses and received about 31%.
* The cost of that alternative is plain in the table: no bus would have gone to rural priority districts.
* Not adjusted for: the truncation of large districts' requests by the 25-bus cap (which understates what a
  ranked rule could do), within-class differences, and how districts would have applied under another rule.
* Sample note: the additionality ratios here use the 368 / 917 sample; R69 will restate them on the main sample.

## Independent re-creation and attack (second analyst, 2026-12-05); corrections to the Result above
* **Reproduces exactly**: classed applications, requests, the five rules and their ratios, with an independently
  written waitlist parse. On the main sample (372 / 889) the additionality ratio for large central metro is 0.87
  (0.90 above) and the adjusted ratios are 2.25 (rule 3) and 1.67 (rule 4), against 2.31 and 1.68.
* **Corrections to my wording, accepted:**
  * "31%" for priority applicants in large central metro is 30% (0.305).
  * "The first two rows reproduce the reviewer's figures" should say three rows.
  * "No bus would have gone to rural priority districts" is wrong: about 15% of rule 4's buses go to districts
    flagged rural that lie in metropolitan counties. What is true: no bus goes to non-core counties, and 263
    priority districts selected as run (small-metro, micropolitan and non-core) would receive nothing; about 259
    priority districts would be served instead of 358.
  * The 93% priority share uses the May 2022 list; counting self-certified districts as the agency does, it is
    98.8% as run and about 66% under a plain lottery.
* **Like for like.** The as-run allocation (38,302) lies within one random draw of the proportional-among-priority
  expectation (36,687): 2,000 simulated whole-application draws give a mean of 36,692, a 95% range of
  33,683–39,682, and 14.5% of draws at or above the realised value.
* **Rule 4 is a fractional allocation** (the marginal class, medium metro, receives 39% of its requests). Its ratio
  to rule 1 is 1.60 with average-2017 values, 1.76 with 2005 values, 1.70 with 2010 values, 1.62 with mixed awards
  at their minimum, 1.66–1.79 with other sources for the priority flag.
* **The values are rough for any one district.** The valuation reports district values from about USD 503,300 to
  below zero, and USD 11,200 to 135,500 within large metropolitan areas; it excludes exposure on the bus, which it
  says matters most in rural areas; 38% of small-metro requests come from rural-locale districts valued at the
  metro average.
* **The comparison holds buses fixed, not dollars**; non-priority rebates are smaller per bus, so rules that shift
  buses to non-priority districts would buy more buses for the same money.
* **Where I do not follow the analyst.** It would delete "the loss comes from drawing at random among priority
  applicants", because the as-run allocation is within noise of a random draw. That is the point of the sentence,
  not a reason to cut it: the allocation as run is what a random draw yields, and a ranked rule would yield 1.6
  times as much. I keep the claim, reworded that way in the summary.
* Also computed by the second analyst (in no result file; recorded here): under rule 4, 79% of buses go to
  districts flagged high-need on the May 2022 list (77% high-need only), 15% to districts flagged rural (13% rural
  only) and 8% to districts flagged tribal; the agency table's criteria agree with the May-list flags for all 344
  selectees present in it. With the valuation's higher-toxicity values the rule 4 ratio is 1.83; with climate added
  (average 2017 bus) it is 1.29.
