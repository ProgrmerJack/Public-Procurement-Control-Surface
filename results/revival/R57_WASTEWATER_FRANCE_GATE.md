# R57: new treatment plants and river quality in France — gate (pre-event data only)

Written 2026-12-05 before any water-quality value is read. France is used because the EU plant register was
unreachable (agency servers down); the EU-wide version follows if and when it can be downloaded. This is link 3
(effectiveness) of the R56 plan.

## Question
When a new municipal wastewater treatment plant is commissioned, does measured river quality downstream improve
relative to upstream of the same plant and to rivers below plants not yet replaced?

## Sentence each outcome would change
* Effect: "Commissioning a new plant cut downstream ammonium by X% within three years (N plants); the gain was Y
  times larger for plants above 2,000 population-equivalents."
* Bounded null: "No downstream change larger than Z% is detectable", which would say station networks cannot see
  plant-level investments and would close link 3 for these data.

## Data
* Plants: national yearly plant layers (Sandre), using each plant's commissioning date as the event date; capacity;
  discharge-point coordinates where given (2020–21 layers), plant coordinates otherwise. Late-registered codes are
  not events; the commissioning date is.
* Rivers: Hub'Eau river-station analyses 2000–2024 for ammonium, 5-day biochemical oxygen demand, orthophosphate
  and total phosphorus; annual station means of log concentration, values below the quantification limit set to
  half the limit.
* Network: HydroRIVERS, to place stations downstream or upstream of a discharge point within 20 km along the river.

## Design (for the later estimate)
Stacked event study, years −5 to +5 around commissioning: downstream stations of commissioned plants against (a)
upstream stations of the same plants and (b) downstream stations of plants commissioned later; station effects and
river-basin-by-year effects; clustering by plant. Primary outcome: log ammonium. Primary sample: plants of 2,000
population-equivalents or more, commissioned 2005–2021.

## Gate
1. Counts: plants by commissioning year and size class; events with a downstream station having at least three
   years before and three after; of those, events with an upstream station as well. Bar: at least 300 events in
   the primary sample with a usable downstream station.
2. Placebo on pre-event years only: for each event use only station-years before the true commissioning year,
   place a fake event four years earlier, and estimate the design. Randomisation: permute which stations are
   "downstream of an event" within river basin (1,000 draws). Bars: interval centred within ±0.03 of zero; placebo
   inside it; half-width at most 0.15 log points for ammonium.
3. Limit of quantification: share of station-years where more than half the ammonium analyses are below the
   limit; bar: under 40% in the primary sample (otherwise the outcome cannot move).
4. Prior work: no published French or European study with this design found by a dedicated search.
No concentration is compared across the true event date at the gate.
