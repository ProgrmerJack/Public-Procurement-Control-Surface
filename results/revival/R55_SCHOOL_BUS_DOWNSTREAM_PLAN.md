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
