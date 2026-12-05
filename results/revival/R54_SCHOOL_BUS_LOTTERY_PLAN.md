# R54 plan: what the 2022 electric school-bus lottery bought

Written 2026-12-05 after an availability check (`research_notes/School bus lottery check/notes.md`) and before any
comparison of winners with non-winners. The git commit of this file is the timestamp.

## What the check established
* The 2022 Clean School Bus rebates were allocated by a random-number lottery, drawn in steps (per state, prioritised
  districts first, a 10% cap per state). 389 districts were selected, more than 99% of them prioritised; 56 withdrew.
* The list of non-winners is public: 1,546 waitlisted districts with federal district ID, priority flag and requested
  buses (928 prioritised). No lottery rank is published.
* An open dataset (World Resources Institute, version 10, June 2026) records committed, delivered and operating
  electric school buses by district and funding source.
* A search found no study using the 2022 or 2023 lotteries. The team behind the earlier diesel-lottery papers is the
  obvious competitor; that risk stands.
* The 2023 waitlist was removed from the agency's site and recovered from a public web archive; it is used only to
  see which 2022 losers re-entered, and its provenance is stated.

## Question
Among prioritised districts that entered the 2022 lottery, how many electric school buses were in service by mid-2026
for winners and for losers, and through which funds did losers obtain theirs?

## Sentence each outcome would change
* "Losing districts had X electric buses in service per district by mid-2026 against Y for winners; Z% of losers got
  buses through a later federal round and W% through other funds. Without a federal award, adoption was W%."
* If losers caught up fully: "The lottery changed who electrified first, not who electrified."

## Design
* Sample: prioritised applicants in 2022 (winners plus waitlisted). Non-prioritised applicants are reported
  separately; almost none won.
* Winners: the agency's selectee list if it can be obtained as a file; otherwise districts recorded with 2022-rebate
  buses in the open dataset, stated as an undercount (withdrawn winners are missing).
* Outcomes (district level, mid-2026): buses operating; delivered; committed; by funding source.
* Estimate: winner minus loser difference with state fixed effects (selection chances differ by state), standard
  errors clustered by state, randomisation inference permuting winner status within state.
* Validity checks, run first: within state, winners and losers must be balanced on enrolment, locale type, poverty
  rate and electric buses committed before October 2022. If the balance test rejects jointly at 5%, the comparison
  is reported as descriptive and the reason sought (for example, the missing withdrawn winners).

## Limits stated in advance
* The open dataset relies on public announcements and may miss buses bought without federal money, which would
  overstate the gap. Reported with that caveat; no correction is attempted.
* Buses in service are a delivery measure. No claim is made about emissions, health or attendance.
* The earlier lottery paper in this journal was published as an Analysis.

## Result (2026-12-05; `results/revival/r54_school_bus_lottery.json`), with the checker's independent re-creation
* Run as specified. Balance within state not rejected (joint p = 0.25; randomisation p = 0.66). An independent agent
  re-created every number from the raw files with its own code: all match to four decimals.
* Prioritised applicants, end of 2025:

| | Winners that proceeded (326) | Losers (917) |
|---|---|---|
| Share with an electric bus delivered or operating | 99% | 8.0% |
| Buses delivered or operating per district | 6.26 | 0.47 |
| Share with any bus committed, any source | 100% (by construction) | 22.8% |

* Difference in buses delivered or operating: 5.76 per district (SE 0.59). Buses not funded by the 2022 round:
  no difference (−0.07 delivered or operating; −0.34 committed, SE 0.46).
* Losers: 708 of 917 have no electric bus committed from any source. 16.9% hold a commitment from a later federal
  round. Strictly non-federal buses are operating in 5.2% of losing districts.
* **Corrections from the checker, all accepted:**
  * Winners here are those who went through with the purchase. Adding the withdrawn selectees (about 54 prioritised
    districts found by approximate name match, since the agency's selectee list has no IDs) lowers the difference in
    operating buses from 4.97 to about 4.2 per selected district, and the share of selected districts with a bus in
    service from 93% to about 80%. The intention-to-treat figures are therefore about 4.2 buses and 80%.
  * "Operating" is imputed from delivery for this programme's buses in the dataset, so "delivered or operating" is
    the measure to quote.
  * The dataset is compiled from news searches and announcements and says it may omit buses; non-federal buses are
    probably undercounted in both groups.
  * The earlier "state, local or other" bucket included other federal programmes.
  * Eight districts hold 2022-round buses but appear on neither list, and bus counts disagree with the selectee list
    for 14 of 319 matched districts. The balance test is sensitive to one district with 69 earlier buses.
* What can be said: three years after the lottery, about four in five selected districts had electric buses in
  service and about nine in ten losing districts had none; winners did not reduce purchases from other funds.
* What cannot be said: anything about emissions, health or attendance; and the exact intention-to-treat effect
  until the selectee list is matched to district IDs exactly.

## R54b: exact intention-to-treat re-run (specified 2026-12-05, before it is run)
* Winners are now the agency's October 2022 selectees matched to district IDs by the R55 crosswalk (385 of 391;
  the 5 ambiguous and 1 without an ID are excluded and their exclusion bounded), whether or not they later
  withdrew. Losers are the waitlisted districts as of the same date, including the 7 later pulled from the waitlist.
* Same sample (prioritised applicants), outcomes, fixed effects, inference and balance test as R54.
* Reported separately: selectees whose award was for non-electric buses (14) and mixed awards (12); the primary
  estimate keeps every selectee.
* Also reported: share of selectees with no bus from the round, by district enrolment tercile, locale type and
  poverty tercile (the "who fails to convert an award" table; descriptive within winners).

## R54b result (2026-12-05; `results/revival/r54b_school_bus_itt.json`): exact intention to treat
* Sample: 368 prioritised selectees (matched by exact name within state; withdrawn ones included) and 917
  prioritised losers. Balance not rejected but borderline on the clustered test (p = 0.09; randomisation p = 0.52).
  The old winner definition reproduces R54 exactly.

| Delivered or operating by end-2025, any source | Selected (368) | Not selected (917) |
|---|---|---|
| Share of districts with an electric bus | 84.0% | 8.0% |
| Buses per district | 5.36 | 0.47 |

* Difference: 76 percentage points (SE 3.3) and 4.82 buses per district (SE 0.52). Excluding or including the six
  unmatched selectees moves it between 4.72 and 4.81.
* Buses not funded by the 2022 round: −0.09 (SE 0.09). No crowding out, and no catching up by losers.
* Losers with a bus in service: 5.2% from strictly non-federal money, 1.3% from later rounds of the programme, 1.3%
  from other federal programmes. A further 17% hold a commitment from a later round, not yet delivered.
* Conversion: 13.0% of selectees with electric awards have no bus from the round. By enrolment tercile, small to
  large: 17.1%, 13.8%, 6.9%. Rural 14.9%, town 10.0%, city 11.8%, suburb 0%. Median 12 months from selection to
  first delivery (quartiles 9 and 15).
* Federal money per additional bus in service: about USD 462,000 (382,000 to 586,000 from the standard error of the
  difference); award amounts at selection, withdrawals counted in full, non-electric awards included.
* Caveats unchanged: the adoption dataset is compiled from announcements and may miss non-federal buses; buses in
  service are a delivery measure.

## R54c: conditioning on the lottery's funding pool (specified 2026-12-05 before it is run)
The lottery was drawn within two funding pools (zero-emission buses; other clean buses) as well as by state and
priority status. R54b conditions on state and priority only.
* Pool of a district: "zero-emission" if every bus it requested (waitlist) or was awarded (selectee file) is
  electric; "clean" otherwise (any propane, natural-gas or other non-electric bus requested or awarded). Districts
  whose pool cannot be determined are listed and excluded from this check.
* Re-run R54b's balance test and its headline differences with state-by-pool fixed effects and permutation of
  winner status within state and pool; report beside the R54b figures. Report the selection share by pool.
* No other change. Whatever it shows is reported; if the headline difference moves by more than its standard
  error, R54b's figure is replaced by this one.

## R54c result (2026-12-05; `results/revival/r54c_school_bus_pool.json`)
* The agency's documents show two funding pools, with zero-emission-only applications eligible for both and any
  application including propane or gas buses eligible for the clean pool only. The split used here is therefore by
  application type, which is what determines a district's chances.
* Selection share among prioritised applicants: 29.0% for electric-only applications (345 of 1,190), 19.1% for the
  others (17 of 89).
* With state-by-application-type effects: share of districts with a bus +77.0 points (SE 3.4; was 76.2); buses per
  district +4.70 (SE 0.52; was 4.82); buses not funded by the round −0.13 (SE 0.09). Balance p = 0.13
  (randomisation p = 0.54). Nothing moves by more than a quarter of a standard error in the headline. R54b stands.
* Among the few non-electric-only applicants (14 winners), the difference is small and imprecise: +1.3 buses
  (SE 1.4).
