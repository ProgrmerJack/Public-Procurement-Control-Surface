# R58: did lottery winners pull their neighbours along? (bus lottery, link 1b of R56)

Written 2026-12-05 before any outcome is related to exposure. The git commit of this file is the timestamp.

## Question
Did districts with more 2022 lottery winners nearby later commit to electric buses more than districts with fewer,
when the difference in nearby winners is due only to the draw?

## Sentence each outcome would change
* Effect: "Each additional winning district within 50 km raised a district's own later commitment to electric buses
  by X points: public purchases spread."
* Bounded null: "No spread to neighbours larger than Z points per nearby winner", which would say the programme's
  additionality stops at the districts it paid.

## Design
* Units: (primary) prioritised districts that applied in 2022 and lost; (secondary) all 2022 losers; (tertiary) all
  districts that did not apply.
* Exposure: number of 2022 selectees among districts whose centroid is within 50 km (25 and 100 km reported as
  secondary, fixed now).
* Why a correction is needed: districts with more applicant neighbours have more winners nearby for reasons that are
  not random. Following the standard recentring approach, the lottery is re-drawn 2,000 times (winners sampled
  without replacement within state and priority group, same numbers as actually selected); each district's expected
  exposure is the mean over re-draws; the estimate uses actual exposure controlling for expected exposure, with
  state fixed effects. Inference is by the re-draws themselves.
* The re-draw approximates the agency's stepwise procedure (state-by-state picks, a cap per state, separate pools);
  it does not reproduce it. Stated as a limit.
* Outcomes by end-2025 (adoption dataset): (a) any electric bus committed that is not from the 2022 round;
  (b) any bus delivered or operating not from the 2022 round; (c) any strictly non-federal bus.

## Gate, run first; the estimate is computed only if all three hold
1. Balance: recentred exposure must not predict pre-lottery variables (log enrolment, poverty, locale, electric
   buses committed before October 2022): joint randomisation p above 0.10.
2. Variation: the recentred exposure must have a standard deviation of at least 0.5 winners in the primary sample.
3. Precision: under the re-draws, the 2.5–97.5 half-width of the coefficient for outcome (a) must be at most 3
   percentage points per additional nearby winner in the primary or the secondary sample.
If any fails: reported, diagnosed, not relaxed; the estimate is not computed.

## Limits stated in advance
* The adoption dataset may miss buses bought without federal money.
* Neighbours may share a bus dealer, utility or contractor; an effect would not say which channel.
* An effect on applying to later rounds is partly mechanical if winners cannot re-apply; outcome (a) for losers is
  not affected by that, but it is noted.
