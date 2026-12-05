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
