# R19 — Sweden: municipal delivered outcomes × competition in the municipality's own tenders

**STATUS: DRAFT, written 2026-12-04 (the day the lead appeared). It must NOT be treated as locked until it is committed
with a "LOCKED" status line on a later date. No outcome has been linked to a real treatment.** The decidability gate
(R18, placebo simulation) has been run.

## Question (precise enough to be answered wrong)
In years after a Swedish municipality's own food tenders drew a single bid, does the organic share of its food purchases
change, relative to other municipalities in the same year and to the same municipality in other years?

## Sentence it changes (rule 13)
* **Effect ≥ 3 pp (ratio 3.01 at 3 pp):** the memo's "delivered outcomes do not respond / untestable" becomes "single-bid
  food procurement lowers delivered organic purchasing by X pp".
* **Null with half-width ≤ 1 pp:** it becomes "delivered organic purchasing does not respond to competition, effects
  above ~1 pp ruled out" (a bounded claim).

## Inputs
* **Outcome (primary):** Kolada U07514, the organic share of the municipality's own food purchases (% by value; source
  Ekomatcentrum survey, largely pulled from Matilda FoodTech purchase records). Years 2015–2024. Municipalities only
  (4-digit kommunkod, not ending "00").
* **Treatment:** TED legacy CSV 2012–2023, Sweden, CPV 15* / 553* / 555*, 1 ≤ n_offers ≤ 200. Buyer organisation number
  212000xxxx is mapped to a kommunkod via `orgnr_kommun_map.csv`: name-based, with 4 manual fixes and joint bodies
  excluded.
  * `treat_t = 1` if the municipality had ≥1 single-bid food award dated t−3..t−1, else 0.
  * Municipalities with no TED food award are in the panel with `treat = 0`.
* **Secondary outcomes (pre-specified):**
  * (S1) Kolada U00502, fossil-independent vehicles in the municipal organisation (%), years 2020–2024. Treatment is the
    same construction from CPV 341* awards. Gate ratio 2.25. Justified because a bounded null (±2.2 pp) also changes the
    sentence.
  * (S2, mechanism) Kolada N15013, meal cost per pupil (kr, log), with the food treatment.
* **H2 (green criteria → delivered outcome): DEFERRED, not part of this run.** The design compares changes in organic
  share for municipalities with green-flagged eForms food awards against all others.
  * With treatment dated 2024 and outcome 2025, there are only 23 treated municipalities and the ratio is 1.82 (fails the
    gate).
  * Including 2025 notices gives 47 treated and a ratio of 2.43, but the timing is contaminated (notices in the outcome
    year).
  * Re-gate when Kolada 2026 values are published: 2024–25 notices → 2026 outcome.
* **Placebo outcome (pre-specified, named 2026-12-04):** Kolada N00090, sick leave among municipal employees (% of
  working time), 2015–2024, same food treatment. It is measured at the same unit (the municipal organisation) and has
  no plausible channel from food-tender competition. Expected effect 0. Fetched; never linked to treatment before the run.

## Model
* `y_mt = β·treat_mt + α_m + γ_t + ε_mt`, OLS.
* **Inference:** placebo reassignment, 1,000 draws. Real treatment patterns are reassigned to random municipalities and
  the two-sided p-value is the share of |β_placebo| ≥ |β|. CRV1 by municipality is reported alongside.
* **Pre-trend test:** add `lead_mt = 1` if the first single-bid award falls in t+1..t+3. Report the lead coefficient;
  any lead with p < 0.05 invalidates the design.
* **Robustness (pre-specified):**
  * treatment = share of single-bid food awards in t−3..t−1 among municipalities with awards;
  * add 2025 outcomes, with eForms 2024 awards in the window;
  * exclude the 10 largest municipalities.

## What would show the approach is wrong
* A significant lead.
* The placebo outcome responds.
* Results driven by the mapping: excluding manually fixed or duplicate-org municipalities changes the sign.
* Fewer than 50 municipalities whose treatment status changes.

## Verification
* Re-derive Kolada national mean organic share by year and compare it with Ekomatcentrum's published national figures
  (e.g. 37% in 2022 for municipalities and regions).
  * **Done 2026-12-04 (outcome only, no treatment link).** The 37% is value-weighted and includes regions, so it is not
    comparable with the unweighted municipal mean (28.9% in 2022). The municipal figures match the report
    (Ekomatcentrum 2023):
    * municipalities at ≥30% in 2022: 105 in Kolada, 105 in the report;
    * Örebro 71.2 → 70.0, Borlänge 67.1 → 68.0, Lund 68.2 → 63.0, Leksand +7.7 pp: all as reported;
    * municipalities whose share rose 2021→22: 84 in Kolada vs 73 in the report (2021 has gaps).
* Hand-check 20 org-nr → kommun mappings (sample already checked: 20/20 correct).
* One fresh-context review of the analysis script before the result is reported.

## Gate (R18)
Organic food: residual SD 5.4 pp, 129 treated municipalities, placebo half-width 0.995 pp, **ratio 3.01**
(`results/revival/r18_sweden_gate.json`).
