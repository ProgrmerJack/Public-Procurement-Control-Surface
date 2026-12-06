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

## Amendment after review by a second analyst (2026-12-06, before any outcome). This section governs where it differs from the text above.
**What the review found, from the agency's own documents and from counts only.**
* **How the draw worked** (programme guide, p. 20): one randomly ordered list; first the highest-ranked application
  in each state, whatever its type; then selection by funding pool and priority status, with electric-only
  applications eligible in both pools and a 10% cap per state. So selection was random within state, priority
  status and whether the application was electric-only, with a different cut-off in each cell. My plan left state
  out of the permutation and had state effects as a second specification. That was backwards.
* **The standard-rate group is not a lottery contrast.** Of its 71 waitlisted districts, 34 are in New York; all 36
  electric-only ones are in New York (34) or California (2); the other 35 applied for propane only. Restricted to
  electric-only applicants outside the 2022 winners it is two states, 37 against 36. The releases print "clean
  school buses" without a fuel, so my plan's use of "bus types from the release" had no basis.
* **My group rule was not symmetric.** 31% of selected rows would have been classified from the award table, which
  exists only for districts that stayed in the programme.
* **The unit is the district** (the agency required one application per district), so state clustering is not the
  design.
* **Reading 3 is mechanical:** it equals one for every selected district still in the table and zero for every
  waitlisted district not selected later. It measures retention, not adoption.
* **Screening differed by arm:** selected applications were reviewed after the draw and some removed; waitlisted
  ones were not reviewed. And 18–38% of waitlisted districts were selected later.
* The reviewer's judgement: after the changes below, the priority group is a credible second-round
  intention-to-treat estimate, with crossover and differential screening stated; the standard group is not.

**Changes, all fixed now.**
1. **Group** is taken from files that existed before the draw: on the agency's September 2023 list of prioritised
   districts = priority (177 selected, 206 waitlisted before exclusions); on neither that list nor the
   self-certifiable list = standard; on the self-certifiable list only = a third group, reported separately. No
   use of the award table or of printed dollars to assign group.
2. **The lottery contrast is the priority group only.** The standard and self-certifiable groups are reported as
   levels by arm, without a difference, test or interpretation. **No statement about a partial subsidy is made.**
3. **Strata:** state by electric-only application. Electric-only is known for waitlisted districts from the
   waitlist's fuel columns. For selected districts it is taken from the release only where the printed amount
   divides exactly into the electric rate for the district's group; otherwise the type is "unknown" and the
   district is left out, with the count reported. Propane-only applicants are reported separately. States without
   both arms in the stratum are dropped.
4. **Excluded from both arms:** districts that held a 2022-round award (the 2022 selectee crosswalk and the
   2022-round rows of the award table). Whether a district applied in 2022 is a covariate.
5. **Outcomes.** Two readings are primary, and the reason there are two is stated here before looking: R68 showed
   that the adoption data record later-round deliveries late (37 districts closed out by the agency, 6 recorded).
   * 1a: an electric bus recorded as delivered or operating in the adoption data, dated 2024 Q2 or later.
   * 1b: 1a, or a 2023-round project the agency lists as "Project Complete" with at least one electric bus.
   I keep 1b although the reviewer would make 1a the single primary: a rebate project can only be complete for a
   district that was funded, so 1b is not measured differently by arm, and 1a alone is known to undercount.
   Process measures, reported as such: funded or complete; any project in the table; absent from the table
   (selected arm only, defined as absence from the table's 2023 rows).
6. **Precision check on the analysis sample, before outcomes:** with the sample and strata of points 1 to 4 fixed,
   the 95% half-width of the stratified difference at shares of 0.5 must be 15 points or less. If not, the priority
   group too is reported as levels only and the round is closed as a lottery contrast.
7. **Estimator:** difference in the share between arms with stratum fixed effects and the pre-specified covariates
   always included (log enrolment, poverty rate, locale, applied in 2022, a bus delivered or operating by 2023 Q4);
   heteroskedasticity-robust standard errors; randomisation inference permuting selection within stratum (2,000
   draws). Sensitivities: without New York and California; clustering by applicant where the applicant is known;
   without covariates.
8. **Balance** as of 2023 Q4 on the same covariates and on buses requested (awarded buses for selected districts,
   stated as such), with a joint randomisation test.
9. **No pooled estimate with 2022.** The two rounds are reported side by side. Overlap between them (districts in
   the 2022 comparison group that were selected in 2023) is counted and stated.
10. **Stated in the result whatever it shows:** selected applications were screened and waitlisted ones were not;
    some waitlisted districts were selected later and stay in the comparison arm, which pulls the estimate toward
    zero; four states have no release and seven jurisdictions have no waitlisted district; 19 announced rows are
    unmatched; nine award-table districts are in neither list.
