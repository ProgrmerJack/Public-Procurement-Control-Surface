# R57 gate: new treatment plants and river quality in France (pre-event data only)

Run 2026-12-05. Plan: `results/revival/R57_WASTEWATER_FRANCE_GATE.md` (not edited). Script `scripts/revival/r57_wastewater_france_gate.py` (`python3 -I ... <stage>`), results `results/revival/r57_wastewater_france_gate.json`. Data: `/home/user/zdata/wastewater/` (`fr_sandre_odp/`, `hubeau/` presence files, `rivers/hydrorivers_eu/`, new `hubeau_values/` with SOURCES.md). Labels: FILE = rows seen; OPENED = page/PDF text read.

**The rule.** No value dated in or after the true commissioning year of a plant that a station is paired with was requested, loaded or used. Cutoff of a station = minimum true commissioning year over the primary-sample plants it is paired with (downstream or upstream, within 20 km along the river). (1) The Hub'Eau request carried `date_fin_prelevement = (cutoff-1)-12-31`, so no later value was downloaded (all 4 parameters; the rows-dropped-at-load counter is 0 for the primary runs, as expected). (2) `load_values()` drops every station-year at or after the cutoff before any statistic and asserts none is left (in the strict and under-2,000 runs, where the cutoff is earlier than the fetch cutoff, it dropped 71,771 and 31,521 ammonium rows, so the drop is active). (3) Bar 1 uses only the station-presence files made earlier from requests without a value field. No concentration was compared across any event date; the only contrasts are inside the fake-event window, which ends the year before the true commissioning year. The estimates below are therefore placebo estimates, not effects.

## 1. Events (Sandre yearly layers 2016-2024, FILE)
24,844 plant codes in the union of the nine layers; 22,770 in the latest layer, 2,074 closed (record from the last layer in which they appear). 75 have a placeholder or missing date (1099-01-01). Event date = `DateMiseServiceOuvrageDepollution` of the most recent record; size = `CapaciteNom` (EH = population equivalents).

| year | <2,000 | 2,000-9,999 | 10,000+ | all |
|---|---|---|---|---|
| 2000 | 493 | 47 | 30 | 570 |
| 2001 | 512 | 52 | 42 | 606 |
| 2002 | 467 | 50 | 40 | 557 |
| 2003 | 443 | 55 | 52 | 550 |
| 2004 | 487 | 64 | 43 | 594 |
| 2005 | 558 | 66 | 41 | 665 |
| 2006 | 940 | 259 | 192 | 1,391 |
| 2007 | 895 | 106 | 60 | 1,061 |
| 2008 | 704 | 136 | 54 | 894 |
| 2009 | 593 | 122 | 58 | 773 |
| 2010 | 504 | 134 | 30 | 668 |
| 2011 | 541 | 132 | 39 | 712 |
| 2012 | 546 | 84 | 24 | 654 |
| 2013 | 556 | 87 | 13 | 656 |
| 2014 | 535 | 76 | 22 | 633 |
| 2015 | 461 | 45 | 11 | 517 |
| 2016 | 320 | 45 | 13 | 378 |
| 2017 | 267 | 41 | 5 | 313 |
| 2018 | 370 | 28 | 10 | 408 |
| 2019 | 319 | 34 | 5 | 358 |
| 2020 | 452 | 34 | 6 | 492 |
| 2021 | 437 | 25 | 13 | 475 |
| 2022 | 263 | 16 | 7 | 286 |
| 2023 | 270 | 28 | 3 | 301 |
| total | 11,933 | 1,766 | 813 | 14,512 |

**Primary sample (>= 2,000 EH, 2005-2021): 2,050 plants** (1,454 of 2,000-9,999; 596 of 10,000+; nature: 2,016 urban, 19 mixed, 9 industrial, 6 private; 1,964 in the latest layer). Events per year 2005-2021: 107, 451, 166, 190, 180, 164, 171, 108, 100, 98, 56, 58, 46, 38, 39, 40, 38. **Coordinates: 1,945 have a discharge-point coordinate (2020/2021 layers), 105 only a plant coordinate, 0 none.** Under 2,000 EH, 2005-2021: 8,949 (7,372 with discharge point, 1,577 plant only).

**Implausible or suspect dates (primary sample).** Hard (inconsistent with the register itself): 51 plants have a commissioning year later than the year of the first layer that lists them (350 among all dated 2000-2023 plants); none dated in the future. Soft: 596 are dated 1 January (4,848 of 14,512 over 2000-2023), including 342 dated 2006-01-01 (785 over all sizes: 2006 has 1,391 plants against about 550-700 in neighbouring years, and 2006 holds 451 of the 2,050 primary events, 22%; this looks like a default date and would put old plants into the sample); 136 have a commissioning year that changes across layers (1,028 overall; 2,890 plants change at least once, 514 between the 2017 and 2018 layers). 1,570 primary plants carry none of the hard flags, the 2006-01-01 flag or the unstable-date flag. The primary analysis keeps all 2,050 as the plan specifies; flag-free results are given as a sensitivity.

## 2. Water-quality data fetched (Hub'Eau analyse_pc, FILE)
All four parameters were fetched for all stations that are paired with a primary-sample plant (<= 20 km along the river) and have at least one presence year before their cutoff: ammonium 3,715 stations / 138,385 analyses; BOD5 3,639 / 133,830; orthophosphate 3,703 / 137,799; total phosphorus 3,197 / 133,590 (2000 to cutoff-1 only). Information run: ammonium for 2,943 further stations paired only with plants under 2,000 EH (96,052 analyses). Requests: 40 stations per call, 0.6 s pause, one to two processes at a time; about 470 calls plus splits. Kept: water support (code 0 or 3), raw or aqueous fraction, expected units (mg/L equivalents), result present. Below-limit rule: remark 10 (below quantification limit) or 2 (below detection limit) with no recorded limit above the result; value = half the limit (limit = `limite_quantification` if given, else the reported result, which holds the limit). Remark 10 with a result above a recorded limit (7% of ammonium rows) was treated as quantified. **Ammonium limits used (mg/L): min 0.004, 10th pct 0.02, median 0.05, 90th pct 0.1, max 2.09**; 26.6% of analyses are below limit. Annual station mean of log value; station-year table saved in `hubeau_values/derived/`.

## 3. Pairing along the network (HydroRIVERS, FILE)
Event point = discharge point where present, else plant coordinate; snapped to the nearest river vertex within 1.5 km (1,780 of 2,050 primary events snapped, 86.8%; 94.8% of 25,161 metropolitan stations). Stations downstream: on the event reach below it or on the downstream path; upstream: the event reach is on the station's downstream path; along-river distance from `DIST_DN_KM` (checked: along-river >= straight-line for all pairs). Within 20 km of a primary plant: 4,588 distinct downstream and 7,828 distinct upstream stations of the Hub'Eau station list (before any requirement on analyses).

**Bar 1, ammonium, presence files only (>= 3 annual presences in Y-5..Y-1 and >= 3 in Y+1..Y+5, Y excluded):** events with a usable downstream station within 20 km: **1,085** of 2,050 (10 km: 685; 5 km: 352); also with a usable upstream station: **480** (230; 74). By size: 761 / 293 (2,000-9,999), 324 / 187 (10,000+). Discharge-point events 1,033, plant-point events 52. Flag-free plants: 845 / 358; excluding all 1-January dates: 790 / 339. BOD5 1,078 / 476; orthophosphate 1,085 / 477; total P 1,077 / 475. Events are not independent: stations are shared and plants cluster on monitored rivers; 2006 contributes 209 of 1,085.

## 4. Bar 3, quantification limit
Downstream station-years before the events (pre-cutoff panel, 1,873 stations, 9,455 station-years): **20.98%** have more than half of the ammonium analyses below the limit (1,984 station-years). Share of analyses below the limit 23.2%; station-years with all analyses below 7.5%; median limit 0.05 mg/L. Strict-cutoff panel 17.96%; downstream of under-2,000 plants 28.9%.

## 5. Placebo (bar 2), ammonium, pre-event station-years only
Design (as run, fixed before any value was read): fake year F = Y-4, window F-5..F+3 limited to Y-1 (the window ends exactly at Y-1) and to each station's cutoff-1; F itself dropped (the true commissioning year is partial; sensitivity keeps it as post); post = F+1..F+3. A station enters a stack with >= 3 annual values in F-5..F-1 and >= 2 in F+1..F+3. Outcome: annual mean log ammonium. Regression of outcome on downstream x post with station x stack and basin x year x stack fixed effects (basin = French hydrographic district, "circonscription administrative de bassin" of the Sandre layer, taken from the nearest paired plant), estimated by projection, SE clustered by plant (stack). (a) controls = upstream stations of the same plant; (b) controls = stations whose earliest downstream plant is >= 5 years later and which are not paired with the plant. Randomisation, 1,000 draws, seed 45: (a) permute the downstream/upstream label of stations within each plant's stack; (b) permute treated status across the stations of each stack within each basin (counts preserved; labels move with the station for all years). Interval = 2.5-97.5 percentiles of the permuted estimates.

| | stacks (plants) | stations | rows | estimate | SE (plant) | rand. interval | centre | half-width | inside |
|---|---|---|---|---|---|---|---|---|---|
| (a) upstream | 139 | 421 | 3,264 | +0.0914 | 0.0392 | [-0.0947, 0.0885] | -0.0031 | 0.0916 | **no** (by 0.003) |
| (b) later downstream | 358 | 513 | 207,395 | +0.0406 | 0.0247 | [-0.0571, 0.0553] | -0.0009 | 0.0562 | yes |

Information only (same design, not bars):
- Year F kept as post: (a) +0.0565 (SE 0.0347), interval [-0.0805, 0.0740], 166 plants; (b) +0.0367 (0.0210), [-0.0501, 0.0494], 415 plants.
- Strict cutoff (min over all dated plants of any size paired with the station): 21 and 100 plants; (a) +0.016 (0.124), half-width 0.264; (b) +0.0004 (0.070), half-width 0.140.
- Flag-free plants only: (a) +0.068 (0.042), [-0.104, 0.097], 124 plants; (b) -0.062 (0.024), [-0.049, 0.050], outside, 338 plants.
- BOD5: (a) -0.004 (0.028), [-0.047, 0.051], 136 plants; (b) -0.024 (0.015), [-0.034, 0.030], 357 plants. Orthophosphate: (a) +0.035 (0.029), [-0.064, 0.063]; (b) +0.036 (0.024), [-0.061, 0.058]. Total phosphorus: (a) +0.033 (0.028), [-0.053, 0.052]; (b) +0.069 (0.018), [-0.039, 0.039], outside.
- Plants under 2,000 EH (ammonium): (a) -0.050 (0.047), [-0.106, 0.111], 87 plants; (b) -0.047 (0.020), [-0.041, 0.037], outside, 529 plants.

Reading: half-widths are within 0.15 everywhere in the main runs and the interval centres are within 0.01 of zero; the (a) placebo estimate lies 0.003 above its randomisation interval; (b) in total P, flag-free and under-2,000 runs lies outside its interval. The stations used are those whose data are not cut by another paired plant's date, so the placebo samples are 139 and 358 plants, not 1,085.

## 6. Prior work (bar 4): four searches (2 English, 2 French), pages opened
- **Favre and Demoor (2024), CGDD working paper 66, Rhin-Meuse** (OPENED, PDF text; abstract and introduction read): difference-in-differences on 617 river water bodies; water bodies receiving a new wastewater treatment works financed 2010-2015 versus non-beneficiaries; abstract reports -26% mean ammonium and -11% maximum total phosphorus in the medium term. Water-body level and aid-funded operations, not plant-level downstream/upstream pairing; a French comparison-design study of this question exists.
- Chabe-Ferret, Mermet, Missirian, Reynaud, Bouteloup (2026), TSE report for the Cour des comptes on water-police actions (OPENED; title page and contents only): about enforcement actions, not plants; findings not read.
- Flynn and Marcus (2021), NBER WP 29152 (OPENED; abstract): United States, upstream/downstream difference-in-differences around treatment-facility upgrades, outcome infant health. Not France or Europe.
- Second hand, from Favre and Demoor's literature review: Keiser and Shapiro (2019, US), Chabe-Ferret et al. (2021, nitrates directive, France). A Springer page (Wensum catchment, UK) redirected to a login handler and was not opened. Nothing else is listed because nothing else was opened.

## 7. Gate table
| bar | number | result |
|---|---|---|
| 1 counts (>= 300 events with a usable downstream station) | 1,085 (480 also with upstream) | PASS |
| 2 placebo (centre within +-0.03; placebo inside interval; half-width <= 0.15) | (a) centre -0.003, estimate +0.091 outside [-0.095, 0.089], half-width 0.092: FAIL; (b) centre -0.001, +0.041 inside [-0.057, 0.055], half-width 0.056: PASS | FAIL (a fails) |
| 3 quantification limit (< 40%) | 20.98% | PASS |
| 4 prior work (none found) | Favre and Demoor 2024 found | FAIL |

## Caveats
- Dates: 22% of primary events sit in 2006, 596 are 1 January dates and 342 are 2006-01-01; if these are default dates, true commissioning is earlier than recorded and the "pre-event" windows of those plants may contain post-commissioning values. The rule is applied to recorded dates only. The strict-cutoff run (other plants' dates also respected) leaves 21 and 100 plants.
- Eligibility thresholds of the placebo (3 pre, 2 post values) and the choice to drop F were fixed in the script before running; sensitivity with F kept is shown.
- Plants cluster along rivers and share stations; control stations in (b) appear in many stacks, so clustering by plant understates dependence; the randomisation interval is the calibration. The (b) permutation moves labels among stations of a basin (7 metropolitan districts plus Corsica), which does not reproduce the spatial clustering of real downstream stations.
- Network: 13% of primary events could not be snapped; 1.5 km snapping can put a station on a tributary near a confluence; other plants upstream or downstream are not separated.
- "Year present" in bar 1 means at least one analysis in the year; the after-window is cut at 2024 (events from 2020 have fewer than 5 after-years; 2024 may be incomplete).
- Not done: effect estimate (none was computed; no value on or after a true commissioning year was read); EU-wide version; treatment-level (N/P) changes, which the Sandre layers do not carry.
