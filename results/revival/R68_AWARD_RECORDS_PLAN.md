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
