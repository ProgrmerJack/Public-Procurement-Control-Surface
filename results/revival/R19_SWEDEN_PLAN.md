# R19 — Sweden: municipal delivered outcomes × competition in the municipality's own tenders

**STATUS: LOCKED 2026-12-04.** Locked on the day it was drafted: the user explicitly waived the cool-off rule
("Forget about cooling rule! Run it today!!"). Locked before any outcome was linked to the real treatment; the
decidability gate (R18b, placebo simulation) and a synthetic-outcome test of the script are the only runs so far.
Any change after this commit is a deviation and must be reported as such.

## Question (precise enough to be answered wrong)
In years after a Swedish municipality's own food tenders drew a single bid, does the organic share of its food purchases
change, relative to other municipalities in the same year and to the same municipality in other years?

## Sentence it changes (rule 13)
* **Effect: |β| ≥ 3 pp and placebo p < 0.05** (gate ratio 3.51 at 3 pp, R18b): the memo's "delivered outcomes
  untestable" becomes "single-bid food procurement lowers [or raises: sign reported as found] delivered organic
  purchasing by X pp".
* **Null: placebo p ≥ 0.05.** Report the bound B = |β| + placebo half-width. If B ≤ 1.5 pp: "delivered organic
  purchasing does not respond to competition; effects above B pp ruled out". If B > 1.5 pp: "no detectable response;
  effects above B pp ruled out" (weaker).
* Anything between (p < 0.05, |β| < 3) is reported as found, without the effect sentence.

## Inputs
* **Outcome (primary):** Kolada U07514, the organic share of the municipality's own food purchases (% by value; source
  Ekomatcentrum survey, largely pulled from Matilda FoodTech purchase records). Years 2015–2024. Municipalities only
  (4-digit kommunkod, not ending "00").
* **Treatment:** TED legacy CSV 2012–2023, Sweden, CPV 15* / 553* / 555*, 1 ≤ n_offers ≤ 200. Built by
  `scripts/revival/se_treatment.py` (amended 2026-12-04 after the fresh-context review):
  * every 10-digit org nr in the buyer field (notices listing several municipalities count for each) → kommunkod via
    `orgnr_kommun_map.csv` (4 manual fixes, flagged in its `note` column; joint bodies excluded);
  * buyers recorded by name only (most notices before 2017) → "<X>[s] kommun/stad" matched to Kolada municipality
    titles; "Göteborgs Stads Upphandlings AB" → 1480, "Region Gotland" → 0980; joint committees, kommunalförbund and
    Upphandlingscenter excluded. Without this step 2012–16 treatment was mostly missing (FAILURES 2026-12-04).
  * Single-bid municipalities by year after the fix: 10, 10, 12, 17, 24, 30, 27, 39, 32, 41, 37, 38 (2012–2023).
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
  a lead with placebo p < 0.05 invalidates the design (CRV1 p reported alongside). Leads for t ≥ 2021 are
  right-censored (awards observed to 2023).
* **p-values:** placebo p = (1 + #{|β_placebo| ≥ |β|}) / (1 + 1,000). Each arm has its own seeded stream (seed
  20261205, arm name).
* **Robustness (pre-specified):**
  * treatment = share of single-bid food award rows in t−3..t−1, on municipality-years with ≥1 food award in the window
    (the placebo sample moves with the reassigned patterns);
  * add 2025 outcomes, with eForms 2024 awards in the window (notice-level single bid: min tenders = 1, BT-760
    'tenders' else 't-esubm'; any food CPV). Known measurement break: 22 single-bid municipalities in 2024 vs 37–41
    in 2021–23; reported as a robustness arm only;
  * exclude the 10 largest municipalities by 2024 population (Kolada N01951).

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

## Gate
* R18 (superseded): ratio 3.01, but its treatment lost most 2012–16 awards (name-only buyers).
* **R18b (corrected treatment, permutation of real municipality patterns, 300 draws):** organic food 145 treated
  municipalities, placebo half-width 0.855 pp, **ratio 3.51**; vehicles (S1) 104 treated, half-width 2.34 pp, ratio
  2.14 (`results/revival/r18b_sweden_gate_fixed.json`).
* Fresh-context review of `r19_sweden_delivered.py` done 2026-12-04; defects fixed; script tested on synthetic outcomes
  only. It refuses to run until this plan is LOCKED.
