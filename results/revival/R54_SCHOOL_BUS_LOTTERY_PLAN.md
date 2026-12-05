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
