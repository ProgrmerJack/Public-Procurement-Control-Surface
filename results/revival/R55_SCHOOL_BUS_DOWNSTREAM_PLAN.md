# R55 plan: downstream outcomes of the 2022 electric school-bus lottery (gate first, outcome masked by group)

Written 2026-12-05, after R54 (delivery) and before any downstream outcome is compared between winners and losers.
The git commit of this file is the timestamp.

## Question
Did districts that won the 2022 lottery see better pupil attendance, or better test scores, than districts that lost,
once the buses were in service (school years 2023-24 onward)?

## Why these outcomes
They are recorded by education authorities, not by the programme or the districts' bus offices. The earlier lottery
study in this journal (diesel replacements, 2012–2017) reported attendance gains; no study of electric buses exists.

## Sentence each outcome would change
* Effect: "Winning districts' chronic absenteeism fell by X points relative to losers (randomised)."
* Bounded null: "Three years on, attendance and test scores did not differ; a change larger than Z is ruled out."
  Informative only if Z is smaller than the effect the earlier study reported, scaled to the share of the fleet
  replaced. The gate checks this before any comparison.

## Gate (no winner-versus-loser comparison of any downstream outcome)
1. Winners with exact IDs. Match the agency's 391 selectees to federal district IDs by state and name, with every
   ambiguous case listed; flag non-electric awards. The sample then includes selectees who later withdrew
   (intention to treat). Bar: at least 95% of prioritised selectees matched unambiguously.
2. Outcome data. District-level chronic absenteeism or attendance, and district test scores, for at least two
   pre-lottery years (2018-19, 2021-22) and at least one year with buses in service (2023-24 or later), from
   official or widely used compiled sources. Bar: usable for at least 70% of the applicant sample in a post year.
3. Power from pre-lottery years only. Among applicants (winners and losers pooled, labels not used), the standard
   deviation of the change in each outcome between two pre-lottery years, and the implied half-width of a
   winner-minus-loser difference in changes with state fixed effects, by randomisation of labels within state.
4. Benchmark. The effect sizes in the earlier lottery papers, read from the papers themselves, scaled by the share
   of a district's fleet that the award replaced where fleet size is known.
5. Bar for proceeding: benchmark effect at least twice the half-width for at least one outcome. If not, the result
   is "the data cannot decide this yet", logged with what would lift it (more post years, pupil-level data).

## Limits stated in advance
* Awards replaced a few buses per district; any effect on district-wide averages is diluted.
* Post-pandemic attendance is volatile.
* The team behind the earlier lottery papers may be doing this with better (pupil- or route-level) data.

## Gate result (2026-12-05; no winner-versus-loser comparison of any outcome was made)
* Bar 1 passes: 385 of 391 selectees matched to a federal district ID by exact normalised name within state
  (98.45% of prioritised selectees); 5 ambiguous and 1 without an ID are listed, not assigned. 59 matched selectees
  have no 2022-round bus in the adoption dataset (44 electric-only awards, 14 non-electric, 1 mixed).
* Bar 2: district chronic absenteeism is published only to 2022-23, so there is no year with buses in service. Test
  scores (SEDA 2025.2) cover 2019 and 2022–2025; math 2024 is available for 70.7% of applicants.
* Bar 5 fails. Precision from pre-lottery years: ±0.023 SD (math) and ±0.019 SD (reading). Benchmark from the
  earlier studies, scaled to the median 16.7% of a fleet replaced: 0.008 SD (math) and 0.015 SD (reading). The
  benchmark would need to be about three to six times larger to be detectable.
* Diagnosis: the data cannot decide a downstream effect yet. Not a failure of the question. What would lift it:
  attendance data for 2023-24 onward, pupil- or route-level records, or pooling the 2023 and 2024 rounds.
* Use of the gate's by-product: the exact crosswalk allows the delivery comparison (R54) to be re-run as a true
  intention-to-treat estimate including withdrawn selectees.
