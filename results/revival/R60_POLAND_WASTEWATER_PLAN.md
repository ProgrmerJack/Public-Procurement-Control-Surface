# R60: treatment-plant investments and river quality in Poland — specification and gate

Written 2026-12-05 after the intake counts (`results/revival/r59_poland_pairing_counts.json`) and the failed France
gate (R57), before any Polish water-quality value has been compared across an investment year. Link 3
(effectiveness) and link 4 (cost) of the R56 plan. To be reviewed by the second agent before anything runs.

## Question
After a municipal treatment plant in Poland completed a new build, modernisation or extension (2018–2024), did
measured river quality downstream change relative to upstream of the same plant and to comparable rivers, and how
much river improvement did each million zloty buy?

## Sentence each outcome would change
* Effect: "Downstream ammonium fell by X% after the investment (N plants); the gain per million zloty was Y times
  larger for [new builds / small rivers / EU-funded works]."
* Bounded null: "No downstream change larger than Z%": the monitoring network cannot see plant-level investments,
  and link 3 would be closed for Poland.

## What R57 taught, built in here
* In France, rivers were already worsening before a replacement plant opened. So the gate here tests for a
  pre-trend directly, and the estimate is not run if one is found.
* Dates must be real: Polish events are investment completions reported in the national programme's yearly files,
  not register entries.

## Data
* Events: plant-years with a completed investment of type new build, modernisation, extension, or extension with
  modernisation in the yearly programme files, 2018–2024 (748 plants, 1,029 plant-years; sludge-only work
  excluded). For a plant with several event years the first is the event; later ones are recorded as dose.
* Outcome: the inspectorate's river results 2016–2025 (author-supplied), annual station means of log concentration
  for ammonium nitrogen (primary), 5-day biochemical oxygen demand and total phosphorus; values flagged below the
  quantification limit set to half the lowest reported value for that parameter and year, with the share flagged
  reported.
* Location: station coordinates from the yearly monitoring programmes; plants' discharge points from the programme
  files; upstream and downstream within 20 km along HydroRIVERS.
* Cost: plant expenditure and foreign funds in the programme files (reporting-year amounts, summed over the event
  window; stated as a limit).

## Design
Most stations are sampled every third year, so the unit is a station-level long difference: the last result year
before the event year and the first result year at least one year after it.
* (a) Within plant: downstream change minus upstream change (233 events have both).
* (b) Across plants: downstream change at event plants against the same-years change at stations that are not
  within 20 km downstream of any event plant, within river-basin district and sampling cohort (same pair of years).
* Standard errors clustered by plant; randomisation by permuting the downstream/upstream label within plant for
  (a) and event status across stations within basin district and cohort for (b).

## Gate (pre-event years only; no value at or after an event year is read)
1. Pre-trend and precision: for events in 2021–2024 whose stations have two result years before the event year,
   estimate (a) and (b) on the change between those two pre-event years. Bars: randomisation interval centred
   within ±0.03 of zero; placebo estimate inside it; half-width at most 0.15 log points for ammonium in at least
   one of (a), (b). Report how many events enter.
2. Sample: at least 150 events with a downstream station having a result year before and one after (presence
   only).
3. Quantification limit: under 40% of pre-event downstream station-years with more than half of ammonium results
   flagged.
4. Balance for (b): event and comparison stations must not differ in pre-event ammonium level by more than 0.25
   standard deviations after basin-district and cohort effects.
5. Prior work: a dedicated search for Polish or EU-wide studies with a comparison design; any found is cited and
   the claim of novelty adjusted, but this bar does not stop the estimate.
If bars 1–4 hold, the estimate is run once as specified. If bar 1 fails on the pre-trend, the estimate is not run
and the timing source is reconsidered (accession-treaty compliance deadlines by agglomeration size).

## Limits stated in advance
* One or two readings on each side per station; no yearly path.
* Completion is reported by year, not date; the year of the event is dropped from the outcome.
* Expenditure is by reporting year; a total project cost is not published.
* Works contracts could be matched by town name for only 11% of plants, so the competition question is not part of
  this specification.
