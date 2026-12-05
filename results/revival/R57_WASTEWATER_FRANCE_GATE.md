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

## Gate result (2026-12-05; `results/revival/r57_wastewater_france_gate.json`; no value at or after any commissioning year was read)
| Bar | Result |
|---|---|
| 1 Events with a usable downstream station | PASS: 1,085 (480 also with an upstream station); 845 and 358 after dropping suspect dates |
| 2 Placebo four years early, unbiased and precise | FAIL: against upstream stations +0.091 (SE 0.039), just outside its interval [−0.095, 0.089]; against later-commissioned plants +0.041 (SE 0.025), inside [−0.057, 0.055]. Half-widths 0.092 and 0.056, both within the 0.15 bar |
| 3 Ammonium mostly above the quantification limit | PASS: 21% of station-years mostly below it (bar 40%) |
| 4 No published study with this design | FAIL as worded: a ministry working paper (Favre and Demoor 2024, Rhin-Meuse basin) compares water bodies with and without new treatment works and reports ammonium −26% |

* Precision is not the problem: the test can see about ±0.06 to ±0.09 log points, against a published effect of
  about 0.3.
* The problem is a pre-trend. Downstream ammonium was already rising, relative to upstream and to other rivers, in
  the four years before a new plant was commissioned. The information runs agree (suspect-date-free sample and
  total phosphorus both outside their intervals). The plain reading: plants are replaced when the old one is
  failing. A before-and-after contrast would then mix the plant's effect with the end of a deterioration.
* Dates: 342 of 2,050 primary plants carry the placeholder date 2006-01-01, and 596 fall on a 1 January.
* Diagnosis: the question is alive and the data can see an effect of the published size. The event definition is
  what failed: commissioning dates of replacement plants are not exogenous. Not fatal; needs a different source of
  timing.
* This gate stays failed; the estimate as specified is not run. Next specification (R57b), to be written after the
  intake of the yearly portal exports and the EU plant archives: events defined by a recorded rise in treatment
  level, with timing taken from regulatory deadlines where possible (sensitive-zone designations and directive
  compliance dates by size class), the full lead-and-lag path reported, and the effect bounded under stated
  assumptions about the pre-trend.
* Novelty: the French ministry paper must be cited. What remains new is national scale, plant-level upstream and
  downstream pairing, cost and competition, and the second country.
