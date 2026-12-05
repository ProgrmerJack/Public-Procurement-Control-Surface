# R60: treatment-plant investments and river quality in Poland — specification and gate

Written 2026-12-05 after the intake counts (`results/revival/r59_poland_pairing_counts.json`) and the failed France
gate (R57), before any Polish water-quality value has been compared across an investment year. Link 3
(effectiveness) and link 4 (cost) of the R56 plan. To be reviewed by the second agent before anything runs.

## Question
After a municipal treatment plant in Poland carried out a new build, modernisation or extension (2018–2024), did
measured river quality downstream change relative to upstream of the same plant and to comparable rivers?
(Cost per unit of improvement is not part of this specification; cost scope differs between the 2018–21 and
2022–24 files and will be specified separately if this passes.)

## Sentence each outcome would change
* Effect: "Downstream ammonium fell by X% after the works (N plants)."
* Bounded null: "No downstream change larger than Z%": the monitoring network cannot see plant-level works, and
  link 3 would be closed for Poland.

## What R57 taught, built in here
In France, rivers were already worsening before a replacement plant opened. The gate here tests for a pre-trend
directly; a design whose placebo fails is not estimated.

## Definitions (version 2, after the second agent's review; every choice below is fixed)
* **Event.** One per plant. Works = any record in the yearly programme files 2018–2024 of type new build,
  modernisation, extension, extension with modernisation, or "several" (type unstated). Sludge-only works and
  liquidation are ignored. The event's *first year* is the first year with works; its *last year* is the end of
  the run of consecutive works years starting there (ongoing works reported year after year are one event).
  Later, separate runs are not events; plants with one are flagged.
* **Station location.** Coordinates from the earliest programme year in which the station appears. Stations whose
  coordinates differ by more than 1 km across years are dropped.
* **Exposure of a station.** Downstream or upstream of an event plant within 20 km along HydroRIVERS (discharge
  point and station snapped within 1.5 km). A station's *cut-off* is the earliest first year of any event plant
  it is downstream or upstream of.
* **Shared stations.** A station exposed to event plants with different first years is dropped from the primary
  analysis (count reported).
* **One station per side.** For each event: the nearest eligible downstream station along the river, and the
  nearest eligible upstream station.
* **Year pairs.** Main pair: the station's last result year before the event's first year and its first result
  year after the event's last year. Placebo pair: the station's last two result years before its cut-off.
* **Below the quantification limit.** Half of the row's own limit; if the limit is missing, half the lowest limit
  reported for that parameter and year. The share flagged is reported.
* **Outcome.** Change in the annual station mean of log ammonium nitrogen (primary); 5-day biochemical oxygen
  demand and total phosphorus as secondary outcomes.

## Designs
* **(a) Primary: within plant.** Downstream change minus upstream change, for events whose two stations share the
  same pair of years. One observation per plant. Inference: 1,000 random swaps of the downstream/upstream label
  within plant; the interval is the 2.5–97.5 percentiles.
* **(b) Secondary: across plants.** Downstream change at event plants (one station per plant) against the change
  over the same pair of years at comparison stations in the same voivodeship. Comparison stations are those that
  are not downstream within 50 km of any plant with any recorded works (including sludge-only, "several" and
  liquidation), are not within 20 km of an event plant that cannot be placed on the river network, and are
  themselves snapped to the network. Inference: 1,000 permutations of event status across these units within
  voivodeship and year pair; 2.5–97.5 percentiles. Plants that invested before 2018 are not in the files, so
  some comparison stations may be affected by earlier works; stated as a limit.
* Each design is judged by its own placebo. (a) decides the headline; (b) is reported beside it if its placebo
  passes.

## Gate (no value at or after a station's cut-off is read)
1. Pre-trend and precision, on plants whose first year is 2021–2024, using placebo pairs: for each design, the
   placebo estimate must lie inside its randomisation interval and the half-width must be at most 0.15 log points
   for ammonium. Also reported, not a bar: the same on six-year placebo pairs where they exist, since many main
   pairs span six years.
2. Sample (presence only): at least 100 events in (a) and 150 in (b) with a main pair.
3. Quantification limit: under 40% of pre-cut-off downstream station-years with more than half of ammonium
   results flagged.
4. Balance for (b): event and comparison stations must not differ in pre-cut-off ammonium level by more than 0.25
   standard deviations within voivodeship and year pair.
5. Prior work: a dedicated search for Polish or EU-wide comparison-design studies; any found is cited and novelty
   adjusted; not a stop.
If bars 1–3 hold for (a), (a) is estimated once as specified; (b) is estimated only if bars 1–4 hold for it. If
(a)'s placebo fails, nothing is estimated and the source of timing is reconsidered.

## Limits stated in advance
* One reading on each side per station; no yearly path; main pairs span three to six years.
* Works are reported by year, not date.
* Earlier (pre-2018) works are unobserved.
* Works contracts could be matched by town name for only 11% of plants, so competition is not tested here.

## Changes made after the review (defects the second agent demonstrated, all accepted)
Event unit and consecutive-year records; shared stations (212 of 968 downstream stations lie below two or more
plants); non-unique pairs and multiple stations per side; a randomisation bar that could not fail ("centred on
zero"); permutation at station level where treatment is by plant; no basin field in the data (voivodeship used);
a contaminated comparison pool (410 stations 20–50 km downstream, 645 near plants off the network); an ambiguous
rule for flagged values; cost and heterogeneity claims with no estimator (removed); shifting station coordinates.

## Gate result (2026-12-05; `results/revival/r60_poland_wastewater_gate.json`; no value at or after a cut-off was read)
| Bar | (a) within plant | (b) across plants |
|---|---|---|
| 1 Placebo and precision | FAIL: 8–13 plants; half-width 0.28–0.41 | PASS: 111–135 plants; placebo +0.06, interval about [−0.13, +0.14], half-width 0.131 |
| 2 Sample | FAIL: 19–33 plants (bar 100) | PASS: 181–222 (bar 150) |
| 3 Quantification limit | PASS: 10.4% | PASS |
| 4 Balance | — | FAIL: event stations start with higher ammonium (0.38–0.48 standard deviations; bar 0.25) |

* Nothing was estimated.
* Diagnosis. (a) is closed for Poland by the data: three-yearly sampling, shared stations and the need for the
  same pair of years on both sides leave only 19–33 plants. (b) has no detectable pre-trend and adequate precision
  for an effect of the size reported in France (about 0.3), but compares works on dirtier rivers with cleaner
  rivers. That is a specific, fixable flaw.
* Units were consistent across all ten years; 17.6% of ammonium results were below the limit.

## R60b: across-plant design with comparison stations matched on starting level (specified 2026-12-05 before running)
The within-plant design cannot be run in Poland, so this is now the only Polish design; it is weaker than (a)
because it relies on other rivers, and is labelled so.
* Event units, stations, year pairs, flag rule and comparison pool as in version 2.
* Matching: each event station is compared with pool stations in the same voivodeship and the same pair of years
  whose log ammonium in the first year of the pair lies within 0.25 pool standard deviations of its own. The
  comparison value is the mean change of its matches. Event stations with no match are dropped and counted.
* Statistic: mean over event units of own change minus matched comparison change. Inference: 1,000 permutations of
  event status among all units within voivodeship and year pair, re-matching in each draw; 2.5–97.5 percentiles.
* Gate, on placebo pairs for plants with first year 2021–2024:
  1. placebo estimate inside its interval; half-width at most 0.15;
  2. at least 150 event units with a main pair and at least one match (presence for the "after" year; the match
     uses the "before" year, which is pre-cut-off);
  3. balance on variables not matched on: 5-day biochemical oxygen demand and total phosphorus levels in the first
     year of the pair, standardised difference at most 0.25 each;
  4. matched share: at least 80% of event units keep a match.
* If all four hold, the estimate is run once on main pairs: ammonium primary; oxygen demand and phosphorus
  secondary. If not, Poland is closed for link 3 and the French design with yearly data becomes the only route.

## R60b gate result (2026-12-05; `results/revival/r60b_poland_matched_gate.json`): fails on matched share; Poland closed for link 3
| Bar | Result |
|---|---|
| 1 Placebo inside interval, half-width at most 0.15 | PASS: +0.089, interval [−0.130, +0.142], half-width 0.136 (106 plants) |
| 2 At least 150 plants with a main pair and a match | PASS: 158 |
| 3 Balance on oxygen demand and phosphorus | PASS: 0.017 and 0.171 |
| 4 At least 80% of plants keep a match | FAIL: 76.8% (106 of 138) |

* The estimate was not run. As stated before the run, Poland is closed for this link. A wider caliper (0.5) would
  have kept 90%, but it was information only and is not adopted after the fact.
* What the failure means: a quarter of the rivers below investing plants have no comparable river in the same
  region and years, so a result would describe only the rest.
* A pattern worth carrying forward, not a result: in both France and Poland the placebo is positive (+0.04 to
  +0.09): rivers below plants that are about to be rebuilt or upgraded were getting worse beforehand. Works
  follow deterioration. Any design for this question has to deal with that, in any country.
* What would lift Poland: yearly sampling at more stations (not available), or the EU river tables when the
  agency's servers return, which may add stations.
