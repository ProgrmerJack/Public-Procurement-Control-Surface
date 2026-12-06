# R81: the 2023 school-bus lottery as drawn. Rebuild of the selection list and count gate (plan written 2026-12-06 before any release is harvested)

## Why this exists
R68 part B closed the 2023 round because a quarter or more of the districts selected in 2023 are missing from the
agency's current award table and "cannot be identified". The independent assessment of 2026-12-06 showed that this
was wrong: the agency published a news release for each state on 28–29 May 2024 naming every selected district
with its dollars and number of buses, and my own input notes recorded that ("I did not harvest all states"). Two
releases were seen before today (Iowa saved; Wisconsin read). Nothing else of the 2023 selection has been looked at.

## What a rebuilt list would allow (not done here)
An intention-to-treat comparison for a second round; a randomised comparison at a partial subsidy (non-priority
districts were offered USD 200,000 a bus against 345,000); and a comparison group with no later rebate round to
enter, since the 2024 round was cancelled.

## Sources
* The agency's state and regional news releases of late May 2024 on its own site, fetched by plain request from
  the live pages. If a state's release cannot be found live, that state is listed as missing; no other copy is used
  in this pass, and I report the gap to the author.
* Already on disk: the agency's award table export (416 rows for 2023, with district IDs and priority status); the
  May 2024 waitlist (338 rows with district IDs; recovered from a public web archive after the agency removed it,
  provenance stated); the 2023 priority list; the federal district directory.

## The list
One row per selected district as announced: state, district name as printed, dollars, buses, release URL and date.
* **Tier, from dollars per bus:** 345,000 a priority electric award; 200,000 a non-priority electric award;
  25,000–35,000 a propane bus; other values recorded as "mixed or other" with the arithmetic shown.
* **District ID:** matched within state, exact after normalisation, first against the award table's 2023 rows and
  then against the federal directory; ambiguous or unmatched names are listed and not assigned.

## Gate: counts only. No bus outcome and no project status is tabulated by arm.
* G1 *coverage*: the districts found in releases number at least 90% of the agency's own count of selections
  announced in May 2024 (the figure and its source quoted).
* G2 *identity*: at least 95% of announced districts matched to one district ID.
* G3 *reconciliation with the award table*: at least 95% of the table's 2023 districts that are not on the
  waitlist appear in the releases. (Those that do not were added later or announced elsewhere; listed.)
* G4 *arms*: in at least one tier, at least 150 announced districts and at least 100 waitlisted districts of the
  same priority status, with at least 20 states holding both. Counts are given for both tiers.
* G5 *one source for priority status*: share of announced and of waitlisted districts found on the 2023 priority
  list by ID, and how the tier inferred from dollars agrees with it.
Also reported, as a count only: how many announced districts are absent from the current award table, in total
(not by tier, and with no outcome attached).

## What would close what
* G1 or G2 failing: the as-drawn list cannot be rebuilt from live pages; the gap is reported with the states
  missing, and the author decides whether to obtain the list another way.
* G4 failing in both tiers: the round cannot support a lottery comparison of useful size; closed.
* All passing: an estimation plan for the 2023 round (outcomes, estimator, balance, the pooled analysis with 2022)
  is written and reviewed before any outcome is opened.
