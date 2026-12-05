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

## Gate result (2026-12-05; `results/revival/r58_demonstration_effect.json`): fails on precision; estimate not computed
* Balance holds (joint randomisation p = 0.32; child poverty alone p = 0.03, noted). Variation holds (SD of
  recentred exposure 0.755).
* Precision fails: ±4.06 points per nearby winner among prioritised losers and ±3.52 among all losers, against a bar
  of 3. No coefficient on actual exposure was computed or printed.
* Diagnosis. Not a flaw in the identification, and not fatal to the question: the losers are too few (917 and
  1,534) for a per-neighbour effect. The 17,408 districts that never applied were in the plan as a third sample but
  not in the gate's bar, and their noise is about four times smaller. They are also where a demonstration effect
  matters most: districts that had shown no interest.
* This gate stays failed. One redesign follows.

## R58b (specified 2026-12-05 before it is run; no relationship between actual exposure and any outcome has been seen)
* Sample: every district not selected in 2022 (losers and non-applicants pooled), with state-by-applicant-status
  fixed effects. Exposure, re-draws, recentring and outcomes as above.
* The bar is now stated as what the test must be able to rule out, not as an arbitrary width: let K be the mean
  number of non-selected districts within 50 km of a selectee, and h the 2.5–97.5 half-width of the re-draw
  distribution of the coefficient for outcome (a). The test is informative if h × K ≤ 0.19, that is, if it could
  rule out neighbours' extra adoption adding more than a quarter to the direct effect (0.76 districts per selectee).
* Balance and variation bars as before, on this sample.
* If the bar holds, the estimate is computed once for outcomes (a), (b), (c) at 50 km, with 25 and 100 km as
  secondary, and for regular districts only (charters excluded) as a stated secondary sample.
* If it fails, the direction is closed for these data: district-level adoption is too sparse to see spread.

## R58b result (2026-12-05; `results/revival/r58b_demonstration_effect.json`): fails on precision; closed for these data
* Sample 18,942 non-selected districts. Balance holds (joint randomisation p = 0.47; every variable above 0.45).
  Variation holds (SD 0.73).
* Precision: the test could see ±0.96 points per nearby winner. A selectee has on average 40.9 non-selected
  districts within 50 km (median 19), so the bound on total spread is 0.39 districts per selectee, about half the
  direct effect, against the bar of a quarter (0.19). The estimate was not computed.
* Base rates of any later commitment: 4.3% among non-applicants, 22.3% among prioritised losers, 37.9% among
  non-prioritised losers.
* As stated before the run, the direction is closed for these data: later adoption is too rare at district level to
  detect spread of the size that would matter. What would lift it: pooling the 2023 and 2024 lottery rounds when
  their delivery data mature, or bus-level adoption timing.
* The identification itself worked (balance held in both samples). That is worth keeping for a later round.
