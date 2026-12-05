# R49 plan: electricity-price exposure and street-light switch-off in French communes

Written 2026-12-05, after the feasibility notes (`research_notes/Street lighting gate/notes.md`) and before any
outcome after 2021 has been compared across exposure groups. The git commit of this file is the timestamp. It is a
plan, not a result. The lead arose on the same day; the usual cooling-off was waived by the author.

## Question
In the 2022–2023 electricity price crisis, did communes that had lost access to the regulated tariff switch off
public street lighting at night more than communes that kept it, and did they stay dark after prices fell?

## Sentence each outcome would change
* Effect found: "Communes exposed to market electricity prices were X points more likely to switch off street
  lighting in 2022–23 than shielded communes of the same size, and Y% of the gap remained in 2025."
* No effect: "Switch-off spread equally among shielded and exposed communes: the wave was not a response to each
  commune's own price."
Both change the paper; a null is informative only if the first stage (exposed communes' electricity spending rose
more) is shown.

## Rule that creates the contrast (verified from the legal text)
Code de l'énergie L.337-7, in force for local authorities from 1 January 2021: the regulated tariff is open only to
sites of 36 kVA or less of customers that employ fewer than ten people and whose annual receipts do not exceed
EUR 2 million. In 2022 the regulated tariff rose by at most 4%; market-offer customers were not covered by that cap.
Communes near EUR 2 million of receipts almost all employ ten people or more, so the binding line is expected to be
the ten-employee one. This expectation is checked at the gate.

## Data
* Outcome (outside record): Cerema commune file from its public map service: 34,875 communes, class of night-lighting
  practice, date of detected switch-off, 144 monthly satellite radiance values (2014-01 to 2025-12).
* Exposure: headcount band of each commune from the national business register (band 6–9 against 10–19 employees),
  as the administration itself used; operating receipts and personnel spending (OFGL); electricity spending
  (account 60612); membership of a grouping holding the lighting competence (BANATIC).
* Units: communes in the 6–9 and 10–19 bands with receipts of EUR 2 million or less.

## Design
* Primary: difference-in-differences. Exposed = 10–19 employees; shielded = 6–9. Outcome 1: a detected switch-off
  dated 2022Q3–2023Q4. Outcome 2: log night radiance, monthly, with commune and département-by-month fixed effects,
  event time from 2022-09. Standard errors clustered by département; randomisation inference on the exposure label
  within département.
* Sharper version: personnel spending as a running variable for headcount, local comparison around the ten-employee
  line, differenced against 2014–2021.
* First stage: change in electricity spending 2021 → 2022 and 2023 by group.
* Persistence: the same contrast for 2024 and 2025.

## What would show the approach is wrong
* Different pre-trends in radiance or in switch-off dates before 2022 (tested on 2014–2021).
* A placebo line at 20 employees (no rule there) giving a similar "effect".
* No first stage in electricity spending.
* Most communes near the line not paying their own lighting bill (the grouping pays): then exposure is assigned to
  the wrong body and the design is closed.
* Too few classifiable communes near the line (the satellite cannot classify dim communes).

## Gate (pre-2022 data only), to pass before any estimate
* At least 1,500 classifiable communes in each band.
* Placebo event at 2019-09 on 2014–2021 data: the half-width of the group contrast in switch-off share must be at
  most 2.5 points (so that a 5-point effect clears it twice) under randomisation inference.
* At least half of the communes near the line book electricity spending of their own.
If the gate fails, the result is recorded in `FAILURES.md` and the design is closed, not adjusted.

## Known limits, stated in advance
* The satellite passes after midnight and cannot separate public from private light.
* The sensor does not see blue light, so a switch to LEDs looks like dimming. Switch-off (lights out) is the outcome;
  the "partial switch-off or renovation" class is reported separately and is not counted as switch-off.
* Others have used the same satellite record to describe the switch-off wave (Beaudet, Kyba and Castets). The
  contribution here is the exposure contrast, which a search did not find published.
* All communes received a partial price buffer in 2023, so the 2022 contrast is the cleanest.

## Gate result (2026-12-05, pre-2022 data only; `results/revival/r49_street_light_gate.json`)
| Bar | Result |
|---|---|
| At least 1,500 classifiable communes per band | 3,312 (6–9 employees) and 4,507 (10–19) |
| Placebo half-width at most 2.5 points | 1.15 points; placebo estimate −0.03 (SE 0.65) |
| At least half book their own electricity spending | 82% and 96% |

* Pre-2022 switch-off share: 30.2% and 29.7%. Radiance pre-trends relative to 2018: within ±0.022 log points
  (largest in 2014–15); zero within 0.005 on the arcsinh scale. Fake line (20–49 against 10–19): −0.53 points, p 0.37.
* The headcount line binds, as expected: 99.4% of communes with receipts of EUR 1.5–2.5 million have ten or more
  employees.
* The gate passes. The estimate may be run.

## Amendment before estimation (2026-12-05; no post-2021 outcome has been compared across groups)
What the gate showed about exposure, and what follows:
* **Headcount is measured in 2024, not 2021.** No historical band is open. The band is therefore a noisy marker of
  2021–22 tariff status, and eligibility was self-attested in full-time equivalents, which the register does not
  record. The estimate is an intention-to-treat effect of the band and understates the effect of actual exposure.
* **About three quarters of communes in both bands belong to a grouping that holds the lighting competence,** and
  the accounts do not show who pays the lighting bill. This also dilutes the contrast.
* **So the first stage is run first and decides whether the outcome is read at all.** First stage: change in
  electricity spending per inhabitant (account 60612) from 2021 to 2023, band 10–19 minus band 6–9, with
  département fixed effects and randomisation inference. If it is not positive with a randomisation p below 0.05,
  the design is closed as "exposure not separable" and the switch-off contrast is reported only as descriptive.
* **Sample:** classifiable communes only (the placebo was clean there and not when too-dim communes were added).
* **Order and outputs, fixed:** (1) first stage; (2) switch-off 2022Q3–2023Q4 among communes not switched off
  before 2022; (3) monthly radiance event study from 2022-09; (4) persistence, 2024 and 2025; (5) fake line at 20
  employees on the same post-2021 outcomes; (6) the local version around the personnel-spending level where the
  band changes. All six are reported whatever they show.
* **Not claimed in any case:** energy saved or biodiversity effects. The outcome is satellite-detected darkness.

## Result (2026-12-05; `results/revival/r49b_street_light_estimate.json`): design refuted by its own tests
* **First stage fails as specified:** electricity spending 2021 → 2023 rose less in the exposed band (−1.93 EUR per
  inhabitant, SE 0.61). Spending is also reduced by switching off, and account coverage differs by band and year,
  so this outcome was a poor first stage; a post hoc version on communes with rows in both years gives +1.11. The
  pre-stated rule applies: everything below is descriptive.
* **The fake line shows the same contrast as the real one.** New switch-offs in 2022-07 to 2023-12: 30.0% (6–9
  employees), 35.1% (10–19), 41.0% (20–49). Real line +6.8 points (SE 1.4); fake line +7.1 (SE 1.4). Radiance:
  −0.094 and −0.083 log points.
* **No jump at the line:** within ±30% of the personnel-spending level where the band changes, +0.4 points (SE 2.5).
* Reading: in the 2022–23 wave larger communes switched off more, smoothly with size; the tariff line plays no
  visible part. The contrast persists to 2025 (dark share +4.7 points), which describes the wave, not a price effect.
* Closed. Not rescued with the post hoc first stage. What would lift the limit: each commune's actual tariff status
  and supply-contract dates, which only suppliers and energy syndicates hold.
