# R82: the 2023 school-bus lottery, estimation plan (written 2026-12-06 after the R81/R81b counts, before any 2023 outcome is opened; to be reviewed before it runs)

## What I have seen
From R81 and R81b: the announced list (533 rows, 514 matched to a district ID), dollars and buses per row, the
count of announced districts absent from the current award table (169), the waitlist's size and priority flags.
**Not seen:** any bus outcome or project status for any 2023 applicant by arm.

## Sentence the paper would fill
"In the 2023 round, drawn by lottery, X% of selected priority districts had an electric bus delivered by the end
of 2025 against Y% of waitlisted priority districts (difference D1, SE); for districts offered the lower rate,
X'% against Y'% (D2, SE). Z% of selected districts were no longer in the programme two and a half years on."

## Sample
* **Selected (intention to treat):** every district in the May 2024 releases matched to an ID (R81b), whatever
  happened later. States with no release found are left out of both arms (Florida, Alaska, Hawaii, Nevada).
  Districts that entered the award table later (from the waitlist or otherwise) are not "selected".
* **Not selected:** every district on the May 2024 waitlist, including those selected from it later.
* **Group, from the agency's own treatment at the draw.** For selected districts, the funding level printed in the
  release: the priority rate (USD 345,000 for a large electric bus, and the corresponding priority rates for
  smaller electric buses and for propane in the 2023 programme guide, quoted in the output) or the standard rate
  (USD 200,000 and its counterparts). Where the release amount is mixed, or buses are not printed, the group is
  taken from the award table's priority field if the district is still in the table, otherwise from the 2023
  priority list; if none of these settles it the district is counted as "group unknown" and left out, with the
  count reported. For waitlisted districts, the waitlist's own priority flag.
* **Application type** (electric only, or including propane or gas), from the release's bus types and amounts for
  selected districts and from the waitlist's fuel columns for the others, where determinable.

## Outcomes (the three readings used for 2022, defined before looking)
1. **Delivered:** an electric bus recorded as delivered or operating in the adoption data by 2025 Q4, or a rebate
   project in the agency's table (any funding year) with status "Project Complete" and at least one electric bus.
2. **Funded or delivered:** reading 1, or an agency project with status "Funds Awarded".
3. **Any stage:** any electric bus at any stage in the adoption data, or any agency project with an electric bus.
Buses per district on each reading. Among selected districts only, as a description: the share absent from the
current award table, by group.

## Estimator
Selected minus not selected within group, with fixed effects for application type where known, standard errors
clustered by state, and randomisation inference permuting selection within group and application type (2,000
draws). State fixed effects as a second specification. The two groups are estimated separately; their difference
is reported with its standard error but is **not** called the effect of the subsidy level, because priority status
was not randomised.

## Checks fixed now
* **Precision bar, from counts only, before outcomes:** the standard error implied by the arm sizes at shares of
  0.5 in both arms must be 8 points or less in each group that is reported as a lottery contrast. A group that
  fails is reported as levels only.
* **Balance at the draw,** by group: reading 1 as of 2024 Q1 (before the draw), buses requested, enrolment,
  poverty rate, locale, and whether the district had applied to or been selected in the 2022 round. Joint test
  with randomisation p. If balance is rejected at 5% in a group, that group's result is reported with the
  imbalance stated and with the unbalanced covariates added as controls.
* **Timing caveat stated in advance:** the 2023 round's buses had about nineteen months to arrive by 2025 Q4,
  against thirty-eight for 2022, and the adoption data record later-round deliveries late. Reading 1 is therefore
  expected to understate delivery in both arms; readings 2 and 3 are reported beside it, and no comparison of
  levels between rounds is made without this caveat.
* **Pooled estimate** with the 2022 round (R69) for priority districts, with round effects, reported only if the
  2023 priority-group estimate passes the precision bar and balance.

## What would change my mind
A small or null difference in the priority group on readings 2 and 3 would mean the 2022 result does not
replicate. A difference in the standard-rate group close to the priority group's would mean the lower subsidy
bought nearly the same adoption.

## Limits known in advance
Nineteen selected rows could not be matched and four states are out; the waitlist was removed from the agency's
site and recovered from a public web archive; group is inferred from printed amounts for most selected districts;
the award table lists current awards only, so "absent from the table" mixes withdrawal with cancellation by the
agency.
