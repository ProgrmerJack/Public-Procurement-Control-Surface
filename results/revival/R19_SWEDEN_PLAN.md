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
* **Second hypothesis H2 (green criteria → delivered outcome):** among municipalities in Kolada U07514 with both 2024
  and 2025 values, compare the change (2025 − 2024) in organic share for municipalities with ≥1 green-flagged eForms
  food/catering award (BT-06 env-imp, BT-774 ≠ none, or BT-805 ≠ none; CPV 15/55; notice dispatched 2024) against all
  others.
  * Unit: municipality, linked by buyer org nr → kommunkod.
  * Inference: placebo reassignment, 2,000 draws.
  * Gate ratio 2.56 for 3 pp (placebo half-width 1.17 pp; 53 treated). Run despite falling between 2 and 3, because
    either outcome changes a sentence: "green criteria raise delivered organic purchasing" vs "effects above ~1.2 pp
    ruled out".
  * Held-out replication: the 2026 notices (36 further municipalities) against Kolada 2026, when published.
* **Placebo outcome (pre-specified):** a Kolada indicator unrelated to food procurement, to be chosen and named before
  the lock. Expected effect 0.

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
* Hand-check 20 org-nr → kommun mappings (sample already checked: 20/20 correct).
* One fresh-context review of the analysis script before the result is reported.

## Gate (R18)
Organic food: residual SD 5.4 pp, 129 treated municipalities, placebo half-width 0.995 pp, **ratio 3.01**
(`results/revival/r18_sweden_gate.json`).
