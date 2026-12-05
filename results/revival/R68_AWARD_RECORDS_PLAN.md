# R68: the agency's award table and federal spending records (plan written 2026-12-05, 19:20 UTC, before analysis)

Two files supplied by the author on 2026-12-05 and stored under `/home/user/zdata/school_bus/`:
* `epa_awards_export_user/`: the agency's award table export (782 rows: 366 for funding year 2022, 416 for 2023;
  project status, federal district ID, buses by fuel, total awarded, priority status; updated 2026-12-05).
* `usaspending_user/`: federal spending records for the Clean School Bus programme (1,091 assistance awards,
  1,412 transactions, with obligated and outlayed amounts).
Only their structure has been looked at (columns, row counts, value lists). No outcome has been tabulated by arm.

## What they can change
1. Whether the district IDs I matched by name are right (the export carries the official IDs).
2. Which 2022 winners left the programme, from the agency's record instead of the adoption data.
3. Dollars actually obligated and paid, in place of the award at selection.
4. The stage-lag bracket (63–76 points): the agency's status "Project Complete" is an administrative record of
   delivery for both the 2022 and 2023 rounds, in both arms.
5. A second round: the 2023 lottery.

## Known limit, seen in the structure
The export lists current awards. The 2022 rows number 366 where the October 2022 selectee list has 391, so districts
that withdrew are absent. The same will hold for 2023. An intention-to-treat comparison needs the original
selection; for 2022 that list is on disk, for 2023 it is not.

## Part A: the 2022 round (runs first; no change to the estimand)
A1. **IDs.** For 2022 selectees present in both, agreement between my name-matched district ID and the export's ID.
    Selectees I could not assign (6) are assigned from the export where it has them. Any disagreement is listed and
    the headline re-run with the export's IDs.
A2. **Attrition and status.** Selectees on the October 2022 list absent from the export; the export's status by
    district; a two-way table of the export's status against the adoption data's stage for the same districts
    (complete / funds awarded / absent × delivered / any stage only / none).
A3. **Dollars.** (a) The export's "Total Awarded" for 2022 selectees against the award at selection. (b) Spending
    records matched to 2022 selectees by district name within the state of performance (exact after normalisation;
    rules listed; unmatched listed): net obligated and outlayed amounts. (c) Dollars per additional bus on each
    basis, with the same divisor as before (365 × 4.8157) and, under the single priority rule, its own divisor.
    Coverage rule: if fewer than 90% of estimation-sample winners match a spending record, the spending-record
    figure is reported as partial and the export's amount is the main one.
A4. **Administrative outcome, both arms.** A district has a delivered electric bus if the adoption data record one
    as delivered or operating, or the export lists a project for it (either funding year) with status "Project
    Complete" and at least one electric bus. The meaning of each status is taken from the agency's own page or
    guide on disk and quoted; if no definition is found, the assumption is stated. Estimator, sample (single
    priority rule, 368 / 889) and inference as R66 item 1. Reported beside the two existing readings: recorded as
    delivered; any stage. Also the level by arm of districts holding a 2023 project by status.
    **Named sentence:** "On the agency's own completion records the effect is X points (SE), between the two
    readings / outside them."

## Part B: the 2023 round (gate on counts first; a second analyst reviews the specification before any outcome)
Design as fixed in `R64_LOTTERY_PAPER_PLAN.md`, Step 2: priority applicants, selected against waitlisted, state
fixed effects, state-clustered errors, randomisation inference; "any stage" is the headline outcome and delivery
is interim. The non-selected list is the agency's May 2024 waitlist, which the agency later removed from its site
and which was recovered from a public web archive; that provenance is stated wherever it is used.
**Gate (counts only, no outcome by arm):**
B1. 2023 export rows matched to the waitlist: overlap (districts pulled from the waitlist later), duplicates.
B2. Attrition: the number of districts the agency said it selected in May 2024 (from documents on disk) against the
    export's 2023 rows. **If more than 10% of the original selectees are absent, the 2023 comparison is not
    intention-to-treat; it is then reported only with the absent selectees added back as districts with no bus (a
    bound), and labelled so.**
B3. Priority status available for both arms from one source (the 2023 priority list).
B4. At least 30 states with both arms and at least 200 selected priority districts.
B5. Balance on the covariates used for 2022 and on buses requested, within state: not rejected at 5%.
B6. Whether the waitlist is in random-number order and complete (row count against the agency's statements).
If the gate fails on B3–B6 the 2023 round is recorded as closed with the reason; no outcome is tabulated.

## What would change my mind
* A4 far below 63 or above 76 would mean the adoption data are worse than the New York check suggested, and the
  headline would move to the administrative outcome.
* Spending records far from the award at selection would replace every dollar figure.

## Limits stated in advance
* "Project Complete" may lag delivery by months (close-out follows delivery and scrapping); A4 can therefore
  undercount recent deliveries in both arms.
* The export has no non-federal buses; A4 adds information only on federally funded buses.
* The spending records may list the applicant organisation (a contractor) rather than the district.

## Part A result (`results/revival/r68_award_records.json`; 2026-12-05; re-creation pending)
Baseline reproduced (368 / 889; +75.97 points, SE 3.36; 4.76 buses).
* **A1. IDs confirmed.** 341 selectees match the export by ID; all 341 also match by name; no disagreement. The
  export resolves 5 of my 6 unassigned selectees. With them added (372 / 889): +75.9 points (SE 3.3), +4.78 buses
  (0.51), any stage +63.0.
* **A2. Attrition and status.** 44 of the 391 selectees are absent from the export; 42 are in the sample and all
  42 are among the 56 selected districts I had classed as having no bus from the round. Status of the rest: 341
  Project Complete, 25 Funds Awarded. Against the adoption data, for the 365 selected districts:

  | Agency status | Adoption data: delivered or operating | any stage only | none |
  |---|---|---|---|
  | Project Complete (306) | 289 | 4 | 13 |
  | Funds Awarded (17) | 17 | 0 | 0 |
  | Absent (42) | 0 | 1 | 41 |

  The 13 "none" are consistent with the 14 non-electric awards, which the adoption data do not cover. For selected
  districts the adoption data agree with the agency's record, bar 4 districts closed out but shown as not yet
  delivered.
* **Status definitions (agency page, quoted in the output):** "Project Complete" means a close-out form has been
  submitted; "Funds Awarded" an approved payment request; "Selected" no approved payment request yet. The agency
  notes that more buses are deployed than its close-out count shows. So "Project Complete" is a conservative record
  of delivery.
* **A3. Dollars.** The agency's current "Total Awarded" for sample selectees still in the programme is USD 736.6
  million, giving **USD 419,000 per additional bus (346,000–531,000)**; USD 424,000 (350,000–538,000) with the
  single-rule divisor. This equals my earlier proxy, because the districts absent from the table are the ones with
  no bus. Spending records match 357 of 365 winners (97.8%): net obligations USD 804.9 million (USD 458,000 per
  additional bus), with no de-obligation recorded for matched awards; outlay fields are blank for 345 of 358 awards
  and are not usable. The award at selection (USD 462,000) and net obligations overstate what was spent; the
  agency's current table is the main figure.
* **A4. Administrative outcome.** Selected 85.2%, non-selected 10.7%; **+74.5 points (SE 3.1)**, randomisation
  p = 0.001. It lies between the two readings (63.1 any stage; 76.0 recorded as delivered), near the top.
  * Non-selected districts holding a 2023-round rebate: 70 (37 Project Complete, 21 Funds Awarded, 11 Selected, 1
    tentative). The adoption data show a delivered bus for 6 of the 70. The stage lag found in New York is confirmed
    nationally: 37 are closed out and 6 recorded.
  * Limit: the export covers the rebate rounds only. Non-selected districts' buses under the 2023 grant round and
    other federal programmes are still measured by the adoption data alone.

## Sensitivity added after seeing A4 (post hoc, labelled)
Close-out lags delivery, and all 17 selected districts at "Funds Awarded" already have delivered buses. So A4 is
re-run counting "Funds Awarded" projects with an electric bus as delivered, in both arms (A4b), and counting every
project in the export regardless of status (A4c). These bound the rebate-round part of the lag from the other side.

## Part B gate result (counts only; no 2023 outcome by arm has been tabulated)
* B1: 416 export districts for 2023, 338 on the waitlist, 38 on both (pulled from the waitlist later).
* **B2 fails the 10% rule.** The agency selected "more than 550" districts (555 in its table of September 2024);
  the export holds 416, of which 378 were original selectees. Between 24% and 31% of the original selectees are
  absent. The comparison cannot be intention-to-treat.
* B3: priority status in 2023 has two forms (listed, and self-certified). 40% of export districts and 62% of
  waitlisted districts are on the listed sheet; 57% and 80% on either.
* **B4 fails on the listed sheet** (147 or 167 selected priority districts against a bar of 200) and passes only if
  self-certified districts are counted (212 or 236). 37 states have both arms.
* B6: the waitlist has 338 rows in alphabetical order by state; no agency count to check it against.
* B5 (balance) is not run: with a quarter or more of the selected arm missing for reasons related to the outcome,
  a balance test on the remainder says nothing about the draw.
**Decision: the 2023 round is closed as a replication of the 2022 estimate.** The absent selectees' states and
priority status are unknown, so they cannot be added back within the strata in which the lottery was drawn. What
the counts support, and only this, is specified below as R68b.

## R68b, specified now on the counts above (to be reviewed by a second analyst before any outcome is tabulated)
1. **Retention, from counts already in hand (not a lottery contrast):** share of original selectees still holding
   an award: 2022 round 347 of 391; 2023 round 378 of 550–555. And the share closed out: 2022 round 341 of 391;
   2023 round from the export.
2. **A bound for 2023, all applicants, raw:** original selectees = the 378 export districts not on the waitlist
   plus the absent ones (550 − 378, also with 530 and 555), the absent counted as having no bus; non-selected = the
   338 waitlisted districts, including the 38 selected later. Outcome: a bus at any stage in the adoption data or a
   current award in the export. Reported as a difference in raw shares with no fixed effects and no standard error
   claimed as a lottery estimate, because priority status affected selection odds and cannot be conditioned on for
   the absent districts. Labelled "bound, not a replication".
3. Nothing else from the 2023 round.
