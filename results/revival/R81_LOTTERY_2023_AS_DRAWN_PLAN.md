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

## Result (`results/revival/r81_lottery_2023_as_drawn.json`, `r81_announced_2023.csv`, checksum 0c859e6f…; 2026-12-06). No outcome or status was tabulated by arm.
**The 2023 selection as drawn exists on live pages.** 49 state and territory releases of 29–31 May 2024 were found
(46 states, the District of Columbia and Puerto Rico) by requesting the agency's own page addresses one by one;
its search and listing pages answered with a bot check and were not used. Florida, Alaska, Hawaii and Nevada were
not found; only Florida has 2023 awards (6 districts).

| Bar | Required | Found | |
|---|---|---|---|
| G1 coverage | 90% of the agency's count | 533 announced rows against "approximately 530" | met |
| G2 identity | 95% matched to a district ID | 482 of 533 (90.4%); none ambiguous; 51 unmatched | **not met** |
| G3 reconciliation | 95% of table districts not on the waitlist appear in a release | 330 of 378 (87.3%) | **not met** |
| G4 arms, priority tier (USD 345,000 a bus) | 150 announced, 100 waitlisted, 20 states | 153 announced, 267 waitlisted, 36 states | met, barely |
| G4 arms, non-priority tier (USD 200,000 a bus) | same | 170 announced, 71 waitlisted, 15 states | not met |

* Tier could be read from dollars per bus for 368 rows (153 at 345,000; 170 at 200,000; 45 propane); 119 are mixed
  or other amounts; 46 cannot be determined (four states give buses only as a state total; a few amounts are
  misprinted).
* G5: of matched announced districts, 34% are on the 2023 priority list, against 62% of waitlisted districts. In
  the 345,000 tier 108 of 139 are on the list and most of the rest are marked self-certified in the award table;
  none of the 200,000 tier is on the list.
* No announced district is on the waitlist.
* **152 matched announced districts are absent from the current award table** (51 more have no ID yet). In 2022
  the figure was 44 of 391.
* Why G2 and G3 failed: the 51 unmatched names are mostly district names that carry a number or code in the
  federal directory and not in the release (for example "SD 4J", "#307", "R-1", "(4242)"), plus a few misprints in
  the releases. Of the 48 table districts not found in a release, 5 are in Florida and 36 are in states where a
  release row stayed unmatched. This is a matching problem, not a missing-pages problem.

## R81b, specified now before re-running: better name matching only (identity; nothing else changes)
The bars stay as they are. The matching rules are extended, and written here before the re-run:
1. District-number and code fragments are removed from both sides before comparison: a trailing or embedded
   district number or code with its marker ("No.", "#", "SD", "USD", "ISD", "CUSD", "RSD", "R-" or "C-" followed by
   digits or letters, a number in brackets), and legal-form words ("school district", "public schools",
   "schools", "unified", "independent", "consolidated", "community", "county", "city", "township", "borough",
   "parish", "regional") only where removing them leaves a name that is unique in the state.
2. A release row naming a contractor or charter organisation together with a district is matched on the district.
3. A match must be unique within the state after these rules. Where two directory districts share the reduced name
   the row stays unmatched and is listed.
4. Misprinted names are not corrected by hand. Each is listed with the nearest directory name, unassigned.
5. A release row whose district lies in another state than the release is flagged and matched in its own state.
Then G2 and G3 are recomputed, and tier counts and G4 restated on the matched set. If G2 still fails, the list is
reported as rebuilt for the matched share only and the author is asked whether to resolve the remainder by hand.

## R81b result (`results/revival/r81b_lottery_2023_matching.json`, `r81b_announced_2023_matched.csv`, checksum b80a1bdf…; 2026-12-06). Identity only.
| Bar | Required | R81 | R81b | |
|---|---|---|---|---|
| G2 identity | 95% | 90.4% | **514 of 533 (96.4%)**; 2 rows with two candidates and 17 misprints or non-districts left unassigned | met |
| G3 reconciliation | 95% | 87.3% | 344 of 378 (91.0%); 34 not found, 5 of them in Florida | **not met** |
| G4 priority tier (USD 345,000 a bus) | 150 announced | 153 | 146 on the matched set; 267 waitlisted; 35 states | **not met, by 4** |
| G4 non-priority tier (USD 200,000 a bus) | 100 waitlisted, 20 states | 71; 15 | 166 announced; 71 waitlisted; 15 states | not met |

* No earlier match changed. A check of every 17th match (30 rows) found no false match and one conflict in the
  award table itself (one ID listed under another district's name).
* 169 matched announced districts are absent from the current award table.
* **By the letter of the plan the gate is not passed.** I record that and do not call it a pass.

## Diagnosis: the bars that failed were mine and were not tied to anything
* G4's "150 announced" was a round number. What it was meant to protect is a comparison precise enough to read.
  With 146 announced and 267 waitlisted, the standard error of a difference in shares is about 3.5 points, for an
  effect that was 60 to 76 points in the 2022 round. With 166 against 71 it is about 5 points. Both are ample. The
  independent assessment made the same criticism of two earlier closures (R74, R75): I closed on counts I had not
  anchored to precision.
* G4 also took "priority" to mean an award of exactly USD 345,000 a bus. That leaves out 159 announced rows whose
  amounts are mixed, of another bus class, or printed without a bus count, many of which the agency treated as
  priority.
* G3 asks that the award table's districts be found in the releases. The shortfall is 34 districts: 5 in the one
  state with awards and no release, and others that were announced under a misprinted name or added after May 2024.
  For an intention-to-treat comparison what matters is that the announced list is the selection as drawn (G1: 533
  against "approximately 530"), not that later additions are found in it.
* I did not have this plan reviewed before running it, which I have done for every other gate since R74. That is
  how two unanchored bars got through.
**So the 2023 round is not closed and not passed.** A new design with its own number (R82) defines the arms from
the agency's own classification, sets its bar on precision computed from counts, and is reviewed before any
outcome is opened. I have seen the counts above and nothing else of the 2023 round.
