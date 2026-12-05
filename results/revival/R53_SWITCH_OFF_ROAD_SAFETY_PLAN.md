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
