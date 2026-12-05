# R53 plan: what did switching off street lighting do to night-time road casualties?

Written 2026-12-05 at the author's request, before any accident data are downloaded. The git commit of this file is
the timestamp. Origin, stated plainly: the idea arose from data already on disk (the satellite switch-off dates used
in R49), and it concerns a municipal service, not purchasing. It is run because the author asked for it.

## Question
After a French commune switched off its street lighting in the middle of the night, did injury road accidents in
those hours change, relative to the same commune's accidents at other hours and to communes not yet switched off?

## Sentence each outcome would change
* Increase found: "Night-time injury accidents rose by X% (interval) in the hours without lighting."
* No change, tightly bounded: "Switching off street lighting between midnight and 5 am left night-time injury
  accidents unchanged; an increase above Z% is ruled out." This is informative because road safety is the main
  objection to switch-off.
* Not informative: an interval wider than ±10%. The gate below exists to rule that out in advance.

## Data
* Treatment timing (outside record): Cerema commune file, detected switch-off date and class (total switch-off).
  Radiance is not used.
* Outcome (outside record): the national police file of injury road accidents (BAAC), 2014–2024: date, hour,
  commune, inside or outside a built-up area, lighting condition as recorded by the police, severity of each victim.
* Units: classifiable communes; accidents inside built-up areas only.

## Design (for the later estimate; nothing here is run at the gate)
* Triple difference, Poisson: accidents by commune, year-quarter and hour band (0–5 h; shoulder 22–24 h and 5–6 h;
  evening 18–22 h; day), commune-by-band and band-by-quarter effects; exposure = after the detected switch-off, in
  the 0–5 h band. Not-yet-switched and never-switched communes are the comparison; heterogeneity-robust event study
  with leads.
* Check that the treatment is real in the outcome file: the share of 0–5 h accidents that the police record as
  "street lighting not lit" must rise after the detected date.
* Secondary: killed or hospitalised victims; pedestrians and cyclists.

## What would show the approach is wrong
* Leads that are not flat.
* The police-recorded lighting condition not changing at the detected date (the satellite dates would then be wrong
  or the switch-off partial).
* An "effect" of similar size in the evening band, when lights are still on.

## Gate (uses only accidents dated before each commune's own switch-off, and never-switched communes)
* Placebo: for communes whose detected switch-off falls in 2022–2023, shift the date back by four years and estimate
  the triple difference on 2014–2021 data. The placebo estimate must lie inside its randomisation interval, and the
  half-width of that interval must be at most 0.10 log points for injury accidents in the 0–5 h band.
* The accident file must identify the commune and hour for at least 95% of records in every year, with a commune
  code that can be mapped across the 2019 format change.
* A prior-work search must not find the same national design already published.
If any bar fails: recorded, diagnosed (fatal to the question, design flaw, or needs a person), and not relaxed.

## Gate result (2026-12-05; `results/revival/r53_switch_off_safety_gate.json`): passes by its wording, fails in substance
* Data obtained (public mirror of the national accident file, 2014–2024); commune and hour identified for 99.98%.
* Placebo with dates shifted back four years: +0.151 log points for 0–5 h accidents (clustered SE 0.080) and +0.131
  for killed or hospitalised (SE 0.061). A fake switch-off "raises" night accidents by about 15%.
* The bar I wrote ("inside its randomisation interval") was badly designed: permuting fake dates among the same
  communes keeps their common drift, so the interval is centred on +0.136 and the biased placebo "passes". Read
  honestly, the gate fails on two counts:
  * the 2022–23 switchers' night accidents drifted relative to never-switched communes before any switch-off;
  * with group labels permuted across communes, the half-width is 0.170, above the 0.10 bar.
* Diagnosis. The never-switched group contains the large cities (13,702 night accidents against 2,169) and the
  placebo window includes the 2020–21 curfews, which cut night traffic most in cities. The comparison group is
  wrong; the question is not answered either way. The switchers have few night accidents, so precision may be a
  real limit even with a better comparison.
* This gate stays failed. A redesign follows as R53b with its own bars.

## R53b: redesigned gate (written 2026-12-05 before it is run; same data rule: only pre-switch-off accidents)
* Comparison: never-switched communes restricted to the population range of the switchers (5th–95th percentile of
  the switchers' 2021 population), with hour-band-by-quarter effects allowed to differ by population tercile and by
  département.
* Treated: all communes with a detected total switch-off, each with its own date; placebo date = own date minus four
  years for those switching in 2022–2023, estimated on 2014–2019 only (no curfew period).
* Inference: permute treated status among communes within département and population tercile (1,000 draws); the
  interval must be centred within ±0.03 of zero.
* Bars: placebo estimate inside that interval; half-width at most 0.10 for 0–5 h injury accidents; the evening
  pseudo-treated band also inside its interval.
* One redesign only. If the half-width bar fails again, the limit is the number of night accidents in small
  communes and the direction is closed for these data.

## R53b result (2026-12-05; `results/revival/r53b_switch_off_safety_gate.json`): bias fixed, precision fails; closed
* With comparison communes in the switchers' size range and a pre-2020 window, the placebo is unbiased: interval
  centred on +0.009, placebo +0.119 inside it, evening band inside its own.
* Half-width 0.224 log points against the 0.10 bar (0.196 when earlier switchers are added). The treated communes
  had 1,654 night accidents inside built-up areas in six years, 0.045 per commune-year.
* As stated before the run, this is the limit: too few night injury accidents in the communes that switched off.
  A real estimate could only say "no change larger than about ±22%", weaker than the existing English study.
  Closed for these data. What would lift it: a much larger accident record (for example insurers' damage-only
  claims), which is not public.
