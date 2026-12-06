# Reviving the paper for *Nature Sustainability*: analysis memo (v4)

**Date:** 2026-12-04 · **Branch:** `claude/nature-sustainability-paper-fipsaq` (committed locally; not pushed)
**Code:** `scripts/revival/r1–r15*.py` · **Results:** `results/revival/*.json` · **Figures:** `results/revival/figures/fig1–fig6`
**Pre-registrations:** `results/revival/R2_ANALYSIS_PLAN.md` (eForms 2024–25) and `results/revival/R12_REPLICATION_PLAN_2026.md`
(held-out 2026 data). The 2026 plan was committed before its data were fetched. **Correction (2026-12-06,
independent verification):** the 2024–25 plan was written after five months of data had been fetched and looked at
(first estimate −0.020, SE 0.012), and two more months were downloaded before it was committed; it is not a
pre-registration in the strict sense.
**Legal sources:** `LEGAL_DATES.md`, `MANDATES_RESEARCH.md`.

## Status and corrections, 2026-12-06 (read this first)
An independent verification and an independent assessment of the whole project were run on 2026-12-06
(`reports/Independent review of results - verification.md`, `reports/Independent review of results - assessment.md`).
* **Section 0 below is stale.** It is the bottom line of 2026-12-04 (the "already bought" atlas thesis). It does
  not cover the tender-text audit (R43), the legal audit (R45, R46), the school-bus lottery (R54, R64–R70) or the
  gates R72–R80. The current state is at the end of this memo ("R78–R80 and the independent reviews").
* **Verification result:** quoted numbers match stored outputs with the exceptions corrected here; every script
  re-run reproduced its stored file. Design judgement over 18 rows: 4 sound, 9 sound with stated caveats, 5 fragile
  (the 0.155 Gt "above practice" layer and monitoring; mandate pooling and Lithuania; the erosion trend; the atlas;
  the allocation-rule accounting).
* **Corrections made in place today:** the R16 sample description (section 2); "corroborated by national metered
  electricity" removed (section 3; R42 found no corroboration); the pre-registration claim in the header; the
  R64–R66 lottery paragraph marked superseded by R69; the R72 wording.
* **Corrections noted, text left as written with this warning:**
  * the erosion "trend" is a step in 2017 (flat 26.2–26.8% to 2016, then 30.6%); for 2017–23 the within-market
    slope is 0.78 points a year (SE 0.27); the 2026 figure (34.8%) joins a different data build and has no stored
    output; within market, entrant share does not predict single bidding (p = 0.90);
  * "0.0 in 2012–23" for voluntary green criteria holds only with buyer-by-product effects; within buyer it is
    −0.66 points (SE 0.25), and the old and new green flags are different variables;
  * the audit's last layer moved from 0.12 to 0.155 Gt after a rule was clarified following review, rests on four
    instrument groups, and has 12 of 41 baselines from accepted primary sources; "upper bound" wording in R45 was
    withdrawn; all coders were language models, so agreement figures are not validation;
  * atlas denominators vary between passages (37, 38, 39);
  * randomisation p-values quoted as 0.0001 and 0.001 are the smallest the procedures can return;
  * the 7.40 Gt denominator includes the public sector's own production and wages as well as purchases.

## 0. Bottom line (v7, 2026-12-04: conditional thesis; headroom test; rule durability). STALE: see the status block above

### Headline (Analysis)
> **Green public procurement rules often ask for what is already bought. When they ask for more, they close part of
> the gap, and some are withdrawn before they bite.**
> * Ex ante (39 coded requirements, EU, US, Norway, Japan; two coders):
>   * 15 of 38 codable rules were already met by at least a third of purchases, or bound only on a label;
>   * 38 of 39 carry a legal escape clause;
>   * 5 of 39 were deferred, revoked, replaced, repealed or rescinded within three years (both coders).
> * Delivered (Fig. 1):
>   * Where a rule asked for no more than existing practice, we detect no change. The California state fleet ran on
>     its pre-rule trend (within ~1 pp); California ICT is uninformative (minimum detectable effect 28 pp).
>   * Every binding rule with a measured outcome fell well short of full compliance.
>   * The best-identified case is Norway's zero/low-emission ferry tenders. They closed 22% of the headroom in
>     battery energy share (+20 pp) and cut modelled passenger-vessel CO₂e by **24%** (ITT; six estimators −24% to
>     −27%; randomisation p = 0.0001).

**Working title:** "Green public procurement rules often ask for what is already bought".
* Tested and rejected (R40): more demanding rules are not withdrawn more often (5 withdrawals; binding 13% vs
  other 14%; permutation p = 0.30).

### Evidence, in the order of the paper
1. **Fig. 1: delivered change against headroom (R35, R38, R39).**
   * Headroom is the target minus the pre-rule level of the required quantity.
   * The diagonal marks full compliance. Before–after cells are hollow and excluded from every summary.
   * **Panel a (rules):**
     * Slack: California state fleet −0.8 pp; California ICT +1.4 pp (SE 10.1).
     * Binding, with a counterfactual:
       * ferries: +20 pp of 90 pp headroom;
       * EU CVD buses: −15.5 to −0.9 pp depending on the comparison set (rich non-EU; Switzerland −8.9; all
         non-EU), so no robust delivery;
       * Maryland: −12 pp. The rule was replaced in 2024 before it bit.
     * Intermediate: Connecticut non-diesel buses +52 pp, at the full-compliance line; the rule was repealed in 2026.
     * Before–after, shown only: Japan items, the US ZEV order, EGalim ×2, and the Norway 30% rule. All fall below
       the line.
   * **Panels b–c (units inside two instruments):**
     * California ICT: 12 large agencies (7 slack, 5 binding) against 64 comparison agencies given the same
       placebo target.
       * Slack agencies: −15 pp against comparison (SE 24).
       * Binding agencies: +15 pp (SE 17).
       * Slope difference −0.03 (SE 0.32).
       * Covered agencies are indistinguishable from comparison agencies at the same headroom.
     * EU CVD: 27 member states against 13 non-EU countries. No robust level difference (see above).
2. **Rule durability and escape clauses (atlas, R32, R36).**
   * Two blind coders, pre-specified rule. Legal valves are near-universal (38/39), so they cannot discriminate.
     The pre-specified valve test could not run and is reported as such.
   * Withdrawals within three years: EO 14057 (revoked), Maryland ZEB-only (replaced), Connecticut diesel-bus ban
     (repealed), GSA low-embodied-carbon concrete (funding rescinded), Buy Clean California (delayed).
3. **The binding case in depth (Fig. 2; R25, R27, R30, R30b, R31).**
   * Ferries: −24% modelled CO₂e; battery share +20 pp with energy demand unchanged; factor sensitivity −33% to
     −48%; −22% after Enova support closed.
   * Cost upper bound 6,950–7,980 NOK/t, against ex-ante estimates of 2,000–5,000 and the 6,000 exception threshold.
   * Finnish contrast: flat fuel-based emissions.
4. **Extended Data:**
   * award-level pivotality and the proposed EU 30% quality floor (R23, R29; a quality floor, not a green rule; the
     green-criterion contrast is null);
   * the cost side: voluntary criteria show no competition or price penalty in ~12 M awards, including a
     pre-registered 2026 confirmation; mandates pooled +2.5 pp single bidding (CI −0.2 to +5.1);
   * the US federal ZEV on/off series.

### Not shown, and worded accordingly
* 26 of 37 plotted rules have no delivery measure. Only 6 measured cells have a counterfactual. "Often" and "part of
  the gap" are descriptive. Only the ferry design and the NTD comparisons are causal.
* The ferry outcome is modelled. Connection-level metered energy and compensation are requested in
  `INNSYN_REQUESTS.md`, not yet sent.
* The EU CVD unit comparison mixes buses and coaches and depends on the comparison set.

### Removed from the paper (ledger only, section 6)
* erosion; single-bid price associations; € and Mt "stakes"; dose-response detail; greener-winner tests;
* the "three gates", "closed valve" and "deliver little" framings;
* the pooled 14% median, which mixed windows.

## 1. Data

| Source | Coverage | N | Used for |
|---|---|---|---|
| Zenodo 10.5281/zenodo.21176249 (clean raw-TED rebuild) | EU/EEA 2012–23 | 8.18 M awards | R1 |
| Official TED CSV (data.europa.eu `ted-csv`) | EU 2012–23 | 9.6 M awards | R4/R5/R7/R10/R13/R14/R15 |
| TED Search API v3, eForms (green flags BT-06/774/805; tenders BT-759; lowest tender BT-710; winners) | 2024–25 + **2026 held out** | 675 k + 331 k notices | R2, R6, R8, R12 |
| eForms Clean Vehicles Directive reporting (OPT-155/156: total, clean and zero-emission vehicles per contract) | 2024–26 | 6,969 notices | R11 |
| Open Contracting registry (OCDS) | 14 non-EU series | ~4.7 M tenders | R9 |
| Green-supplier registries: SBTi, EMAS (EC register), EU Ecolabel (ECAT), EU ETS Union Registry with verified emissions | 2026 snapshots | 38.5 k firms | R8, R12 |
| National legislation (IT, LT, NO and 25 Clean Vehicles Directive transpositions) | — | — | R7, R15 |
| US FPDS / USAspending archive (all contracts) | FY2012–25 | 57 M actions; 200 k competed base awards ≥$250k (main sample) | generality (`results/revival/us/`) |

## 2. Results (all numbers taken from the JSON outputs)

### R1/R10/R13/R9 — the erosion
* **Single-bid share** (TED rebuild): 26.4% (2012) → 34.2% (2023). In eForms: 33.9% (2024), 33.8% (2025),
  **34.8% (2026)**.
* **Within-market trend:**
  * +1.04 pp/yr on the independent CSV build (SE 0.12);
  * zero in 2012–16, rising from 2017;
  * the shift-share decomposition is within markets (+9.6 pp); sector composition offsets it (−2.8 pp);
  * 82% of markets rise in each carbon tier;
  * worst-case disclosure bound: 21.5% → 26.0%.
  * **By carbon tercile** (within-market, pp/yr): over 2012–23, low 0.81, mid 1.12, high 1.03. Over 2017–23, low 0.83,
    mid 0.69 and high 0.55 (the high-carbon 95% CI includes 0).
* **Drivers (R13):** procedure type, price-only award, frameworks, e-auctions, EU funding, lots, value, buyer type and
  buyer fixed effects explain **≈0%** of the trend (0.93 → 0.92 pp/yr).
* **Supply side:** the entrant share of awards (no win in that market in the previous two years) falls from ~30%
  (2014–18) to ~23% (2020–23), i.e. −1.2 pp/yr (p < 10⁻⁴). Distinct winners per 100 awards fall by 0.70 a year
  (p = 0.0001).
* **Europe vs elsewhere (R9):** EU +1.16 pp/yr; 14 non-EU series −0.40 pp/yr; difference +1.57 (p = 0.0001).
* **Directive 2014/24** staggered DiD: +3.5 pp [−0.4, +7.4]. The reform did not reverse the trend.

### R6/R5/R12 — prices
* **Single bid, within buyer:** +12.3 log points (TED, N = 1.30 M); +14.9 (eForms 2024–25); **+15.4 (2026,
  pre-registered H3)**.
* **By number of bids:** prices fall monotonically, to −23% (TED) and −32% (eForms) at 10+ bids.
* **Green criteria:** +1.1% (TED, p = 0.045); +0.1% (eForms, n.s.).

### R14 — magnitudes (TED-visible contracts, 2019–23 average; notified values, order of magnitude)
* Single-bid value: €128 bn a year. Embodied emissions in single-bid awards: **51 MtCO₂e a year** (23%). That is 9 Mt a
  year more than at the 2012–16 share.
* Excess cost: **€14.8 bn a year** (conservative €9.4 bn).
* Cost of applying green criteria to the same contracts: **€1.4 bn a year** (upper bound €2.7 bn).
* Ratio: **10.8×** (conservative 3.4×). The excess cost is 3.2× the carbon value of the embodied emissions at €90/t.

### R2/R5/R12 — voluntary green criteria and competition
* **eForms 2024–25 (locked plan):** −2.2 pp single bidding within buyer (CI −3.3 to −1.0).
* **TED 2012–23:** 0.0 pp within buyer × market (SE 0.4).
* **Adoption event study:** no rise after adoption.
* **2026 held-out (pre-registered H1): −1.0 pp, upper bound +0.4 pp. Confirmed.**

### R7/R15 — mandates
| Design | First stage | Single-bid effect |
|---|---|---|
| Italy CAM (2016–17; triple difference vs 26 countries) | not measurable in notices | +1.8 pp (SE 3.8, code permutation) |
| Clean Vehicles Directive (2021–23 staggered, 25 countries) | +3 pp green criteria (p = 0.14) | +3.5 pp (SE 2.6); stacked clean-control 0.0; vs non-covered vehicles +2.1 |
| **Lithuania** (10% → 50% → 100% GPP 2021–23; vs LV+EE) | **+8 pp green-criteria text (p = 0.002)** | post +2.1 pp (SE 1.7); dose +6.9 pp at full mandate (p = 0.009); vs 10 CEE countries +3.7 (p = 0.017) |
| Norway (≥30% environmental weight, 2024; exploratory) | not observable (flags unreported) | −1.9 pp (p = 0.06) |
| **Pooled (IT, CVD, LT)** | | **+2.5 pp (95% CI −0.2 to +5.1)** |

### US generality (FPDS; `results/revival/us/us_results.json`)
* **Single-offer trend** (within office × PSC4), pp/yr:
  * main sample: +0.24 (SE 0.13);
  * FY2012–23: +0.53 (SE 0.17);
  * awards ≥$25k: +0.51 (SE 0.10);
  * all standalone awards: +0.58 (SE 0.14).
* **Sustainability clauses** (FAR 52.223 / energy-efficient / bio-based / environmentally preferable):
  * single offer: −0.005 (SE 0.012) within office × PSC4 × FY; −0.022 (SE 0.006) with office FE + PSC4 × FY FE;
  * log(offers): +0.007 to +0.050.
* **Prices:** FPDS has no buyer estimate, so the bid-versus-estimate premium cannot be tested. Post-award cost growth
  for single-offer awards is ≤1%.
* **Carbon-intensive NAICS:** no interactions are significant.

### R16 — stringency and "teeth" (`r16_stringency_and_teeth.py`, Fig. 6)
* **Sample (corrected 2026-12-06 from `r16_stringency_and_teeth.json`; the earlier text gave 3.59 M, 8.3%, a p90
  of 60% and 17% → 28%, which do not match the stored output):** 2.09 M weighted (MEAT) awards with aligned
  criterion names and weights. 6.2% carry an environmental criterion; the p90 of its weight is 67% (mixed
  technical-environmental criteria). The average weight rose from 16% (2012) to 31% (2023).
* **Dose-response** (within buyer; reference = no environmental criterion):
  * single bid: 0.0 / −1.4 / −0.6 / −0.9 / −0.3 pp for the 0–5 / 5–10 / 10–20 / 20–30 / >30% bins; per +10 pp, −0.07 pp
    (SE 0.07);
  * price per +10 pp: −0.02% (SE 0.12);
  * with buyer × CPV4 fixed effects: same conclusion;
  * pure environmental criteria: same conclusion.
* **Teeth** (winner in EMAS / Ecolabel / SBTi; EU ETS emissions per installation):
  * no consistent dose-response;
  * isolated positives: EMAS at >30% weight; Ecolabel in contested tenders;
  * EU ETS: null (12 k awards, 608 firms).
* **Lithuania, price step:** −6.6% (SE 5.3) against LV+EE; −31% (SE 12) against 10 CEE countries. This is not credible:
  estimates are sparse and erratic, so the step is **not identified**.

### R11 — delivered clean-vehicle outcomes (null)
* 4,240 notices (2,833 single-result) report the vehicles bought.
* Effect of a contested tender:
  * zero-emission share: −0.3 pp (SE 1.5);
  * clean share: +2.3 pp (SE 3.6).
* Price per vehicle: single bid −0.7% (SE 12%; N = 1,232).
* Green flags show no association with zero-emission share.

### R8/R12 — greener winners (not confirmed)
* **2024–25 exploratory:**
  * contested +0.33 pp (p = 0.04); single-bid −0.02 pp;
  * raw gaps are cross-country composition (FE ladder, Fig. 4a).
* **2026 pre-registered:**
  * contested +0.12 pp (p₁ = 0.23); interaction −0.24 pp (p₁ = 0.07). **H2 not confirmed.**
  * Wider registries (EMAS, Ecolabel, EU ETS) are also null.

## 3. Framing and venue (honest)

**Working title (Analysis, v7):** "Green public procurement rules often ask for what is already bought". It replaces
"deliver little beyond existing practice" (v6), which the ferry result contradicts, and "delivers only as far as its
requirements exceed existing practice" (v5), which claimed an untested dose-response.

**Strengths an editor will see:**
* one measurable quantity (ex-ante slack) linking instrument-, award- and outcome-level evidence;
* a binding case with a delivered outcome and null placebos (Norwegian ferries), plus a US federal binding case;
* a policy-relevant measure (headroom) that legislators can compute before adopting a rule; the COM(2026) 590
  quality floor is quantified in Extended Data;
* breadth and two pre-registrations on the cost side.

**Remaining desk weaknesses** (independent desk review, 2026-12-04: ~40% sent out as is, 55–60% if restructured):
* the binding case is one country;
* no instrument has slack, cost and delivery all measured;
* the atlas has 12 heterogeneous cells;
* the outcome is modelled. (An earlier version of this line said "corroborated by national metered electricity";
  R42 later found that municipal metered electricity does not corroborate it. Removed 2026-12-06.)
* Work in progress addresses each: ferry cost per tonne; metered energy; robust estimators (done, R27); a second
  binding case (R28 partial); a 25–30-cell double-coded atlas.

**Display items (planned):**
* Fig. 1: delivered change against headroom, cells plus units inside ICT and CVD (built: `results/revival/figures/fig1_headroom.png`, R39; R33 and R37 are superseded);
* Extended Data: award-level pivotality and the 30% floor (R23/R29; `results/revival/figures/fig2_floor_pivotality.png`, R34), moved out of the main figures;
* Fig. 2: Norway ferries, event study and placebos, mechanism, cost bound (R25/R27/R30/R31);
* Extended Data: cost side (voluntary criteria; mandates), formerly Fig. 4;
* Extended Data: erosion, price associations, stakes, dose-response, greener-winner tests, US federal ZEV.

**Preprint (resolved 2026-12-04):** keep Research Square rs-8767793 (v1, CC BY 4.0, no Nature imprint). Do not withdraw
it, and do not post the new paper as its v2. Disclose it, and the earlier NS submission, at submission. Cite it in Methods
where its data processing is reused, and recycle no text. Draft wording: `Nature_Sustainability_Revival/PREPRINT_DISCLOSURE.md`.
Optional: a corrective v2 of the same study that lists the claims since withdrawn (section 4).
## 4. Earlier claims withdrawn (unchanged)

* Directive −7.2 pp: now +3.5 on clean data.
* RDD: dead.
* E-PRTR +65%: a size artefact.
* Governance-contingent premium: refuted.
* N = 21.6 M: inflated by the 2018 vintage.

## 5. Reproduction

Order: `r1` → `r2_fetch` / `r2_parse` / `r2_green` → `r4` (download + build) → `r5` → `r6` → `r7` → `r8` → `ocds/*` → `r9` →
`r10` → `r11` (fetch + analysis) → `r12` (after the 2026 fetch with `YEARS=2026`) → `r13` → `r14` → `r15` → `r3_figures`.
Environment variables: `DEPOSIT`, `EFORMS_DIR`, `TEDCSV_DIR`, `CVD_DIR`, `REGISTRY`. The registry build script is in
`scripts/revival/registries/`.

### R32/R33 — Slack atlas double coding and organising figure (2026-12-04)
* Coder 2 recoded 40 cells blind to coder 1 (instrument, requirement and window only). Agreement: 85% class,
  α nominal 0.744; α interval 0.946 on share (37 pairs). NJ duplicate (cell 12) was dropped, leaving 39 cells.
* Adjudication rules: (i) a baseline measured after the rule applied is not slack evidence (timing amendment);
  (ii) the unit follows the requirement; (iii) the last 1–2 years before application; (iv) aggregate quotas use
  baseline/target. Each change is recorded in the `adjudication` column.
* The figure plots x = adjudicated attainment (mean of the two coders where not adjudicated). y = delivery evidence
  tier, coded from the atlas and our own estimates. Data: `results/revival/fig1_slack_atlas_data.csv`.
* Limitation, stated in the figure title and caption: delivery is measured for 9 of 37 cells, all chosen by data
  availability. The figure shows where the evidence sits; it is not a cross-instrument test.

### Independent desk review, fresh context (2026-12-04, after R32–R34)
* Reviewer setup: no memory of earlier reviews. Its package was cleaned of all earlier verdicts (sections 0, 2 and 3,
  Figs 1–2, disclosure draft). It judged the work assuming all results are true.
* Verdict: borderline, leaning decline; ~25–30% chance of being sent out, ~45–50% with the fixes below.
* Main objection: the thesis is a conditional, and the atlas cannot test it. 28 of 37 cells have no delivery measured,
  and no slack cell does. The slack-valve refinement looks like it can absorb any outcome.
* Fixes, ranked:
  1. Measure delivery for 3–4 slack cells (Buy Clean CO/NY/MN, CA state fleet) plus more binding cells, with one
     outcome definition, and report the slack–delivery gradient.
  2. Code valves open/closed for all cells before looking at delivery, using two coders; otherwise demote valves.
  3. Use metered ferry energy and cut the retired material.
* Fig. 1: put the size of the delivered change on the y-axis and plot unmeasured cells as a rug. Format: Analysis.


## 6. Ledger: tested designs and analysis detail (moved out of the bottom line)

### Tested designs not in the paper, and the R17–R31 analysis detail (moved from section 0 on 2026-12-04)
* **Delivered environmental outcomes:** competition does not change the zero-emission or clean share of vehicles bought
  (4,240 Clean Vehicles Directive contracts).
* **Greener winners (2024–25 exploratory):** not confirmed in the pre-registered 2026 replication.
* **Environmental weight → certified-green or lower-emitting winners** (2.1 M awards; EMAS, Ecolabel, SBTi, EU ETS):
  * EMAS winners +0.20 pp at weight >30% (p = 0.02, base 0.42%);
  * Ecolabel winners +0.13 pp in contested tenders only (p = 0.014, base 0.17%);
  * no consistent dose-response, and EU ETS winners show no emissions difference.
  * This is weak evidence at best, given the number of outcomes tested.
* **Lithuanian mandate chain:**
  * mandate → green criteria used (+8 pp, p = 0.002) → single bidding (+2 to +7 pp);
  * the price step is not identified (sparse estimates);
  * the delivered step is not observable.
* **Delivered-outcome designs closed at the decidability gate (2026-12-04; not run; details in `FAILURES.md`):**
  * *French canteen organic share × catering competition/criteria:* SD 15.1 pp; 573 matched buyers. Gate-validation
    runs (R17, user-requested) give honest ratios 0.4–1.6 against a 3 pp effect. The 2025 canteen campaign plus DECP
    2024–26 budget is ~2.5–3.
  * *UK DEC measured energy × energy-contract competition/criteria:* there is no owner field, so the link is at local
    authority level only. R17 with placebo inference gives honest ratios 0.9 (green; 5 councils) and 1.1 (single bid;
    8 councils). The only well-powered contrast is any energy contract (79 councils, ratio 3.9), which does not test
    competition or criteria: −0.9% CO₂/m², placebo half-width ±1.3%.
  * *Clean Vehicles Directive targets × bus registrations:* targets non-binding for most countries; ratio <1.
* **R19, Sweden, locked plan, run once on 2026-12-04 (cool-off waived by the user):** does single bidding in a
  municipality's own food tenders change the organic share of the food it actually buys (Kolada U07514, 2015–24,
  286 municipalities, 143 treated, 141 switchers)?
  * **Bounded null.** β = +0.50 pp (CRV1 SE 0.43; placebo p = 0.28); placebo interval [−0.39, +1.40] pp, mean share ≈ 27%.
    Single bidding does not lower delivered organic purchasing by more than ~0.4 pp, and effects above 1.4 pp in
    either direction are ruled out.
  * Validity checks all pass: lead +0.66 pp (placebo p = 0.26); placebo outcome (staff sick leave) p = 0.55; mapping
    check same sign; 141 switchers.
  * Secondary: fossil-independent fleet (U00502, 2020–24) +0.01 pp, placebo interval ±2.2 pp; meal cost per pupil
    −0.1% (±2.1%).
  * Robustness: share treatment +1.39 pp (p = 0.08); with 2025 outcomes +0.67 pp (p = 0.12; 2024 eForms coverage break);
    without the 10 largest +0.42 pp. None changes the conclusion.
  * The lead has the same sign and size as the main estimate, so the small positive point estimate is not interpreted.
  * Files: `results/revival/R19_SWEDEN_PLAN.md` (locked, commit 5e5d4a7), `scripts/revival/r19_sweden_delivered.py`,
    `results/revival/r19_sweden_delivered.json`; gate `r18b_sweden_gate_fixed.json` (ratio 3.51).
  * Closed at the gate or unavailable: waste fuel (0.83), Norway building energy (0.18), Italy organic canteens,
    Denmark/Finland organic series (FAILURES).
* **R21, is a binding mandate binding? (2026-12-04, descriptive, new data: US National Transit Database 2025 inventory):**
  * California ICT requires large transit agencies to make 25% of new bus purchases zero-emission from 2023.
  * Before it bound (2020–22), 13 of 18 large agencies already bought ≥25% ZEB (median 45%). After (2023–25), 7 of 18
    bought <25%, five at 0% (early-purchase credits allow this; not verified per agency). The requirement sat below
    practice.
  * Nationally, ZEB share of new transit buses rose from 0% (2015) to 18% (2024). States without a transit mandate
    (CT 31%, MO 29%, IN 25%, WA 25%) matched or exceeded California (23%); NJ, with a 2019 purchase law, bought 0.7%.
    Associations only.
  * A causal mandate test is not decidable now: ~22 large CA agencies and few 2024–25 deliveries; other state mandates
    bind from 2026–30.
  * EU CVD bindingness could not be measured: eForms vehicle counts are inconsistent; EAFO registrations mix coaches
    with city buses (FAILURES).
  * Scripts `scripts/revival/us/r21_ntd_ict_bindingness.py`, `scripts/revival/r21_cvd_bindingness_check.py`.
* **R22, Norway ferries: binding requirement → delivered emissions (2026-12-04; gate only, no real link):**
  * Data:
    * Statens vegvesen market overview per 1 Jan 2026: 130 connections; current-contract start years, mostly 2019–21.
    * Endpoints mapped to 120 municipalities via Kartverket place names; 42 endpoints ambiguous within county.
    * Miljødirektoratet municipal accounts: "Passasjer" shipping CO₂e by municipality, AIS-based. Usable 2016–24 only
      (zero before 2016). The 2016–19 national total is near-constant, so possibly calibrated.
  * Gate (re-tendered contract start 2017–24 as event; 83 treated municipalities; placebo, 300 draws):
    * all municipalities with passenger traffic: half-width 0.12 log, ratio 1.35 at −15% and 2.97 at −30%;
    * ferry municipalities only: 1.17 / 2.57.
    * The ratio depends on ferries' share of municipal passenger emissions, which cannot be measured without the link.
  * The decidable version needs connection-level energy/CO₂ by year. It exists in Ferjedatabanken: the vegvesen
    workbook's compressed Power Pivot model holds `Tab_Energiforbruk` (connection × year × energy carrier) and
    `Qry_Ferjer` (vessel × energy carrier), but the format was not decoded. Access requires a Skyttel API request.
  * Competition side held: 213 Norwegian ferry awards in TED 2012–23 (single-bid share 9–40% a year after 2017).
  * Scripts: `scripts/revival/r22_norway_ferry_*.py`; results `results/revival/r22_norway_ferry_gate*.json`.
* **Slack atlas, first cells (2026-12-04; `results/revival/slack_atlas.csv`).** Slack = share already compliant before
  the requirement applied.
  * Slack:
    * Buy Clean California 2022: 72/90 facilities (80%) already at or below the industry-average limits (DGS study,
      Jan 2025); 68% after the 2025 adjustment.
    * California ICT: 13/18 large agencies (72%) already compliant.
  * Binding:
    * EGalim: 31% of canteens at ≥20% organic in 2021; 12% met both targets.
    * EU CVD: 1/27 countries at the ZE bus target in 2019–20 (EAFO, coaches included, a lower bound).
    * Norway ferries: ~0 electric ferries before the 2015 decision.
    * Lithuania: first stage +8 pp.
  * Pattern so far: binding cells show delivery (CVD registrations up sharply in DNK/FIN/ROU/LTU; ferries electrified;
    EGalim partial) and, where measured, cost (Lithuania +2–7 pp single bidding). Slack cells show neither.
  * Binding on a label: US EPAct 1992 AFV mandate. Acquisitions were 1.0–2.6× the requirement in FY2003–20, but
    alternative fuel stayed at 0.5–5.3% of federal fleet fuel (DOE FEMP), and petroleum use rose 271M → 319M GGE.
    Compliance without delivery.
  * US federal ENERGY STAR purchasing (EPAct 2005): 2005 market penetration median 23.5% across 42 sub-categories
    (7 at ≥50%), so binding for most. Specifications are revised as penetration rises ("moving bar").
  * Emerging typology: slack (no cost, no delivery) / binding on the delivered attribute (delivery; cost where
    measured) / binding on a label (compliance, no delivery).
  * Descriptive; the cells are not yet comparable. Voluntary EU criteria await the pivotality test (R23: fetching
    BT-720 winning and BT-710 lowest tender values, 2024–26).
* **Slack atlas: inclusion and coding rule (fixed 2026-12-04, before further cells are added).**
  * **Universe:** statutory or regulatory green public-procurement requirements in the EU (EU-level and national), the
    US (federal and state), Norway, Japan and Korea that set a checkable standard on what is bought (share,
    label/class, emission or GWP limit, fuel/drivetrain).
  * **Inclusion:**
    * a public source quantifies practice before the requirement applied;
    * the source is not chosen for its result;
    * every instrument that meets these conditions is coded, whatever its result.
  * **Slack measure:** share of buyers, facilities, products or market already meeting the requirement in the last
    1–2 years before it applied. The unit follows the requirement's own unit.
  * **Timing amendment (2026-12-04, before the atlas expansion):** following Ellerman & Buchner (2008, ERE 41:267),
    compliance measured after a rule applies is not evidence of slack.
    * Each cell records `baseline_timing`: pre-adoption, post-adoption/pre-binding, or ex-post.
    * Ex-post cells are recoded or dropped: Buy Clean California 2022 (facility EPDs from the Jan-2025 study) and
      EPAct AFV (FY2000–02).
    * Post-adoption/pre-binding cells are flagged for anticipation.
  * **Class:** slack if ≥ 2/3 already compliant; binding if ≤ 1/3; intermediate otherwise. "Binding on a label" if
    compliance is met by an attribute that does not fix the environmental outcome (e.g., flex-fuel capability).
  * **Outcomes coded separately:** delivery (the environmental attribute or quantity actually delivered) and cost
    (competition/price), each with its source; "not measured" where absent.
  * **Candidates still to code:**
    * EU Energy Efficiency Directive Art. 6 (central-government purchases in the highest energy-label classes);
    * EU Energy Star Regulation (office equipment, to 2018);
    * EPBD near-zero-energy public buildings (2019);
    * US EO 13423/13514 (EPEAT, biobased), EO 14057 (federal ZEV);
    * Buy Clean CO, NY, NJ, MN, OR;
    * state transit ZEB mandates (NY, IL, MA, NJ);
    * Japan Green Purchasing Act;
    * Korea mandatory green-product purchasing;
    * Italy CAM;
    * Norway 30% environmental weight.
* **R23, pivotality: do award criteria change who wins? (2026-12-04; full 2024-01–2026-11 eForms).**
  * The spec was fixed in the script before the full run. A fresh-context review found 5 defects; fixes D1–D4 are
    labelled post-hoc in the script and applied before any use of the results.
  * Sample: 91,740 single-lot awards with one lowest (BT-710) and one winning (BT-720) value; 16,746 buyers; 25 countries.
  * Exclusions:
    * winner < lowest (11,330); ratio > 3 (5,471); winner > highest tender (2,485);
    * Spain (21,803; VAT-inclusive winning values);
    * 14 countries with winning = lowest in every row (e.g. CHE).
  * Rates: the lowest bid wins 87% of quality/cost awards; price-only awards show 4.6% non-lowest (the noise floor).
  * Green flag in quality/cost awards: winner ≠ lowest +1.6 pp (SE 0.9; country × CPV2 × year FE) and +1.9 pp (SE 1.0)
    within buyer; premium over lowest +0.1–0.2% (ns).
    * Placebo in price-only awards: +0.25 pp (ns).
    * Green → single bid −4.3 pp (SE 1.6).
  * Quality weight ≥ 30% vs < 30% (COM(2026) 590 final, Art. 98(4), verified in the Commission text of 9.9.2026):
    * 77% of quality/cost awards already meet it;
    * winner ≠ lowest +5.0 pp (+5.8 pp within buyer);
    * premium +0.8% (SE 0.1).
  * Dropping exact VAT-rate ratios: green +1.7 pp, ≥30% +4.8 pp.
  * Reading (Gate 2, award-stage slack): quality criteria decide ~8% of awards beyond noise. Green criteria add ~2 pp
    (upper bound ~3.5) at no premium, which is why they are costless. The proposed 30% floor would change winners in
    ~5–6 pp more awards at ~0.8% price.
* **R25, Norway ferries: a binding green procurement requirement → measured emissions (2026-12-04).**
  * A fresh-context review found 3 defects. All three are fixed and labelled post-hoc in r24/r22b/r25 before the final
    run; all were diluting the effect:
    * no-IMO vessels joined one electric register row;
    * name-vote municipality mapping;
    * unbinned event-study endpoints.
  * Design:
    * 2017–24 re-tenders under the post-2015 low/zero-emission requirement.
    * Electrification from a 2024–25 AIS snapshot × the vegvesen vessel register: 42 electrified and 31
      non-electrified re-tendered connections.
    * Outcome: municipal passenger-ship CO₂e (Miljødirektoratet / Kystverket AIS model), 2016–24; TWFE with 1,000
      permutation draws.
  * First stage: re-tenders under the requirement are mostly electrified (2017–20 contracts) vs few pre-2017 contracts.
  * Electrified re-tender: passenger CO₂e −29.6% (log −0.350, SE 0.091, placebo p = 0.001; 177 municipalities, 52
    treated).
    * Event study, binned: leads −0.02 / −0.04 / −0.01; lags −0.11 (yr 0), −0.38, −0.46, −0.50, −0.58 (yr 4), −0.47
      (≥5).
    * MarU car-ferry segment (400–4,999 GT, non-transit): −58.6% (log −0.881, SE 0.165, p = 0.001).
  * Placebos:
    * non-electrified re-tenders +1.5% (p = 0.88) / +19.7% (p = 0.26);
    * fishing +4.1% (ns) and cargo +7.9% (ns) in the same municipalities (ITT +1.3% / −3.4%, ns).
  * Policy effect (ITT, all 2017–24 re-tenders): −23.7% (log −0.271, SE 0.070, p = 0.001; 79 treated
    municipalities); car-ferry segment −45.3% (p = 0.001).
  * Heterogeneity-robust estimators (R27, `results/revival/r27_ferry_robust.json`), primary outcome, log
    passenger-ship CO₂e:
    * ITT: TWFE −0.271 (SE 0.070); Gardner imputation −0.304 (0.074); LP-DiD −0.294 (0.084); stacked clean-control
      −0.285 (0.071).
    * Electrified: TWFE −0.350; imputation −0.374; LP-DiD −0.400; stacked −0.367 (SEs 0.09–0.10).
    * Sun–Abraham leads flat (−0.03 / −0.02 at −3 / −2); lags −0.28 (yr 1) to −0.50 (yr 4).
  * Callaway–Sant'Anna (R30b, moderndid, doubly robust):
    * never-treated controls ATT −0.305 (SE 0.070); not-yet-treated −0.312 (0.070); dynamic −0.325 / −0.329;
    * pre-period bands all cover 0;
    * so all six estimators (TWFE, imputation, LP-DiD, stacked, Sun–Abraham, CS) give −0.27 to −0.31 log
      (≈ −24% to −27%).
  * Hardening (R30, `results/revival/r30_ferry_hardening.json`):
    * randomisation inference with B = 9,999: ITT p = 0.0001 (studentised 0.0003); electrified p ≤ 0.0005.
    * Mechanism (MarU car-ferry segment, ITT): AIS energy demand +0.09 log (SE 0.08, not down); battery share of
      energy +20.1 pp (SE 3.7) from ~9.5% pre; CO₂e −0.60. The drop is delivered through electrification, not reduced
      service.
    * Electrification-factor sensitivity (car-ferry ITT): −33% (factor 0.70), −38% (0.80), −45% (0.95), −48% (1.00).
    * Support regime: cohorts starting ≤2021 (Enova infrastructure support open) −0.30 (SE 0.08); ≥2022 (after
      closure) −0.22 (SE 0.11). The estimand is the requirement plus available support; grant receipt is not
      controlled (bad control).
  * Caveat for the MarU car-ferry segment: Sun–Abraham long leads trend upward (+0.19 to +0.45 at −5 to −7, late
    cohorts only). That segment fell before treatment for 2023–24 cohorts (shared-quay spillovers or MarU early-year
    artefact). It is secondary only; the pre-specified Miljødirektoratet outcome is the headline.
  * National context (MarU, car-ferry segment): battery share of energy 13% → 37%; CO₂e 383 → 260 kt (−32%),
    2016–2024.
  * Independent metered check (SSB energy balance, table 11561, row 12.2.4 "Kysttransport", electricity):
    * 8 GWh (2016), 24 (2018), 90 (2019), 229 (2020), 319 (2021), 380 (2022), 422 (2023), 447 (2024), 447 (2025);
    * the jump coincides with the 2019–21 wave of re-tendered contracts.
    * MarU's 92 GWh of battery energy in 2016 exceeds the 8 GWh metered: confirms early-year over-assignment
      (bias toward zero).
  * Limitations:
    * MarU models electric vessels with a fixed electrification factor, so this is AIS-verified electric operation
      with modelled emissions;
    * MarU applies current power-system data, so retrofits may appear early (bias toward zero);
    * electrification status is observed in 2024 (first stage), so the ITT is the policy estimate;
    * gate was 1.77 at −20% / 4.05 at −40%.
* **R28, second binding case: US federal ZEV order (EO 14057, Dec 2021; revoked Jan 2025) (2026-12-04).**
  * Data: GSA Federal Fleet Report open data FY2011–2025, agency × FY tables 5-1 (fuel by agency incl. electricity,
    GGE), 5-3 (inventory by fuel type), 5-4 (acquisitions). Two-row headers fixed; low-speed EVs included consistently.
  * Binds: ZEV share of fleet 0.55–0.69% in FY2016–21 against a 100% light-duty acquisition target.
  * Delivered vehicles and energy: ZEV fleet share 1.6% (FY23), 2.9% (FY24), 3.9% (FY25); federal fleet electricity
    38k → 492k GGE (FY21–25, ×13).
  * Petroleum per vehicle flat (548–590 GGE) as the fleet grew; stock turnover is slow and the order was revoked.
  * Agency dose-response (FY2016–25, agency + FY FE): +1 pp BEV share → −3.0% petroleum per vehicle (SE 0.6). This is
    ~3× mechanical substitution, so it is confounded and not causal. PHEV −1.0% (SE 0.7, ns).
  * On/off test (acquisitions table 5-4, reproducing GSA's official totals exactly). ZEV share of purchases excluding
    USPS: 0.3% (FY21), 3.3% (FY22), 14.4% (FY23), 13.1% (FY24), 2.4% (FY25, after revocation by EO 14148 and a GSA
    pause on ZEV orders).
    * USPS bought 3,224 / 5,053 ZEVs in FY24/25 with its own IRA funding, so the all-agency FY25 share stays 13.5%.
    * A second researcher's file gave FY23 7.3%: its agency sum double counts subtotal rows (173,745 vs the official
      57,915 acquisitions).
  * Reading: a binding requirement on the drivetrain moved purchases and electricity use, and purchases collapsed when
    it was withdrawn. A fleet-level petroleum effect is not yet visible (claim vehicles and electricity, not tonnes). FY2012 edition looks incomplete (fleet 455k vs ~640k).
  * Scripts: `scripts/revival/us/r28_federal_fleet_panel.py`, `r28b_federal_zev_delivery.py`.
* **R29, the proposed EU 30% quality floor (COM(2026) 590 Art. 98(4)): policy display (2026-12-04).**
  * Data: R23 frame, 91,740 single-lot eForms awards 2024–26.
  * Regimes: 59.2% price-only, 26.3% quality ≥30%, 7.7% quality <30%, 6.8% criteria missing.
  * Correction to the earlier framing: the floor is slack only for quality-weighted awards (77% of those already
    comply). It binds for the 72% of awards below it, mostly price-only, unless Art. 98(5) derogations apply.
  * Within country × CPV2 × year, relative to price-only awards (associational):
    * winner ≠ lowest: +3.7 pp (q < 30%) and +9.2 pp (q ≥ 30%);
    * premium over lowest: +0.5% and +1.4%.
  * Implied if all below-floor awards moved to ≥30% quality with no derogation: winner changes in +6.3% of all awards;
    mean premium +1.0%.
  * Script `scripts/revival/r29_quality_floor_policy.py`; `results/revival/r29_quality_floor_policy.json`.
* **Policy context from the Commission's own impact assessment (SWD(2026) 591, read in full by the framing
  researcher, 2026-12-04):**
  * Attempts to estimate unit prices from EU tender data "were not successful".
  * Environmental impact is assessed only as uptake (GPP could reach "40% of all procurement procedures").
  * Targets do not show "whether they produce improvements on substance".
  * Monitoring indicators are uptake shares.
  * Where suppliers already operate near the benchmark, award criteria "may be artificial and generate limited
    effects" — the slack mechanism, in the Commission's words.
  * The Regulatory Scrutiny Board's first opinion was negative, partly because the environmental problem was "not
    sufficiently analysed".
  * Norway 30% rule cell: ~57% of procurements met it in 2023 (pre-rule), 75% in 2025.
  * Preprint rs-8767793: keep, disclose with the earlier NS submission, explain the differences; do not post the new
    paper as v2. Notes: `research_notes/Binding green procurement evidence gaps/framing_scope_preprint.md`.
* **R31, ferry cost per tonne: ex-post UPPER BOUND (2026-12-04).**
  * Numerator (2025 NOK, real; sources in `research_notes/Binding green procurement evidence gaps/
    norway_ferry_cost_energy_subsidy.md`; CPI SSB 03014):
    * state ferry net-cost growth +654 MNOK/yr (Storting answer 687: 1,598 → 2,549 MNOK, 2021 → 2025 budget);
    * county growth +596 MNOK/yr (~16% real 2019–24 after net→gross correction);
    * grants 1,717 MNOK (Enova ferry 443 + Hordaland 2016 274 + NOx fund 1,000), annuitised at 4% over 15/30 years.
  * Denominator: tonnes avoided 176–194 kt/yr (R27 ITT estimators × 741 kt pre-treatment passenger CO₂e in 79
    treated municipalities).
  * Result: ≤ 6,950–7,980 NOK/t, an upper bound because it attributes all real compensation growth (service,
    capacity, price adjustment) to the requirement. Published ex-ante estimates: 199–5,000 NOK/t; the regulation's
    exception threshold is 6,000 NOK/t.
  * A point estimate needs connection-level compensation via offentleglova requests (Statens vegvesen post 72 by
    contract 2010–26; county contract payments; operator connection budgets).
  * So for the paper's one causal binding case, slack (~0 electric pre-2015), delivery (−24% ITT) and a bounded cost
    are now measured together.
* **Cross-country contrast: Finland (descriptive, 2026-12-04).**
  * Finnish municipal ferry emissions (Syke ALas, subsector 'Lau', built from route-level fuel consumption supplied by
    the tendering agency, Varsinais-Suomi ELY) were flat: 20.0 kt CO₂e (2019) → 20.0 kt (2024); 19–25 kt in
    2005–2024.
  * Finnish ferry tenders scored emissions (e.g. 30/100 points) but did not require them until the 2026 Lake
    Finland contracts.
  * Norway's car-ferry segment (MarU) fell 358 → 260 kt (2019 → 2024, −27%) under the binding requirement.
  * No other country has a mature binding multi-connection ferry requirement:
    * Denmark: 2 routes;
    * Sweden/Västtrafik: from Dec 2025;
    * Netherlands: from 2029;
    * Scotland: state fleet purchase.
  * Finland's 2026–27 contracts allow a future pre-registered replication. Data: `/home/user/zdata/second_case/`;
    notes `second_case_ferries_elsewhere.md`.
* "Europe-specific erosion" and "thinning markets limit climate procurement" are **withdrawn**.


### R35–R37 — Delivery measures, pre-specified valve test, Fig. 1 v2 (2026-12-04)
* Order of work:
  * The valve rule and test were committed first (`R35_VALVE_RULE.md`, 473fe8a).
  * The headroom-units amendment A1 followed (b2617a2), still before any new delivery measure.
  * Then the delivery measures (415e665): NTD bus DiD for CA ICT, CT, MD and NJ (NJ not yet measurable), with 2,000
    placebo reassignments; the CA state fleet against its pre-rule trend; the CVD against Switzerland and the
    within-EU headroom slope; the Japanese items digitised from the ministry figure.
* Valve coding: two coders, blind to shares and delivery.
  * Coder 1: 38 OPEN, 1 CLOSED. Coder 2: 36 OPEN, 3 CLOSED. Raw agreement 94.9%, α 0.48 (low because the
    variable is near-constant).
  * Two disagreements (EGalim organic, NJ Transit) were settled by the literal V3 text ("across ... contracts").
    Final: 38 OPEN, 1 CLOSED (MBTA, applies from 2030).
  * Valve types: V1 (buyer-judged qualifier) in 25–26 cells; aggregation (V3) in 9–16; deferral, suspension or
    repeal (V4) in 5–8, including the EO 14057 revocation, the Connecticut repeal (2026) and the Maryland
    replacement (2024).
* H2 not testable (0 closed binding cells with measured delivery). Valves are demoted to the Discussion, as the rule
  requires.
* Exploratory, not claimed: the two binding cells that moved backwards have the strongest valve types. These are
  national aggregation (CVD) and replacement before application (Maryland). This is post-hoc.
* Files:
  * `results/revival/r35_delivery_measures.{csv,json}`
  * `r36_valve_coder{1,2}.csv`
  * `r36_valve_adjudicated.csv`
  * `r36_valve_agreement.json`
  * `r36_valve_test.json`
  * `figures/fig1_atlas_test.{png,svg}`


### R38/R39 — Unit-level headroom test and Fig. 1 v3 (2026-12-04, after a fresh-context desk review)
* The desk review put the chance of being sent out at 15–20%. Its main points:
  * the v6 headline outran the evidence;
  * slack was barely tested;
  * the pooled 14% mixed windows;
  * Fig. 1 should plot delivered change against headroom with a full-compliance diagonal;
  * Fig. 2 (quality floor) belongs in Extended Data;
  * durability (withdrawn rules) is a finding in its own right.
* R38 design: units inside ICT (agencies) and CVD (countries), with comparison units given the same placebo target,
  so that mean reversion is common to both groups. Fixed window: first three years after application.
* Result: no differential delivery against comparison at the same headroom in either instrument. For CVD this
  depends on the comparison set: rich non-EU −15.5 (SE 6.2), Switzerland −7.95 (SE 1.5), all non-EU excluding
  TR/UA −0.9 (SE 6.1). The comparison slope cannot be identified, because most non-EU baselines are about 0.
* Files: `scripts/revival/r38_unit_headroom.py`, `r39_headroom_figure.py`,
  `results/revival/r38_unit_headroom.{json,csv}`, `figures/fig1_headroom.{png,svg}`.


### R40 — Withdrawal against headroom, and minimum detectable effects (2026-12-04)
* Hypothesis from the third fresh desk review: demanding rules are withdrawn more often. It is not supported:
  * the withdrawn rules' mean headroom is 75.6 against 66.5 for the others (exact permutation p = 0.30);
  * withdrawal rates are 13% for binding rules and 14% for the others (Fisher p = 1.0).
* Minimum detectable effects (80% power): California ICT cell 28 pp; ICT slack agencies 66 pp; ICT binding agencies
  47 pp; ferry battery share 10 pp. The California ICT nulls are uninformative. The slack evidence rests on the
  California fleet trend: 3 pre-years, residual SD 0.8 pp.
* The same review also found inconsistencies, now fixed:
  * the cover letter listed Extended Data items as core evidence (rewritten);
  * the strengths list cited a hook that has moved to Extended Data (updated);
  * California ICT is coloured "intermediate" but described as asking for no more than practice: both are true,
    since its 25% target was below its 26% baseline. The figure label now says so.
* Fig. 1 now shows the headroom of all 37 coded rules as a marginal rug.
* Verdicts of the three fresh-context reviews (25–30%, then 15–20%, then 15–20%) agree on the binding constraint:
  the evidence base, that is, one clean causal case with a modelled outcome, a non-sampled atlas and few
  counterfactual cells. Presentation is not the constraint.
* Remaining fixes need:
  * metered ferry data (requests drafted, to be sent by the author);
  * a defined sampling frame for the atlas (months);
  * a second identified binding case.

### Gate check of two outside leads (2026-12-04; no data analysis run)
* **Lead A: does public procurement spill over to private markets?** Notes:
  `research_notes/Lead A market spillover/notes.md`.
  * Literature: the general claim already has causal precedents at local scale:
    * Simcoe & Toffel 2014 (JEEM): +2.11 private LEED buildings, SE 0.69; 26 treated cities;
    * Corts 2010 (JEEM): E85 stations.
  * The Norwegian ferry, Chinese Ten Cities and Japanese cases are claimed (interviews, before–after) but never
    estimated. Novelty: medium.
  * Decidability:
    * national or global spillover has 1 treated country → not decidable;
    * Norwegian counties (11–15 treated) with Enova grant counts (national SD ~35 on a mean of 45 per year, driven
      by the grant programme) → ratio well below 2;
    * Chinese pilot cities (25 vs ~255) need paid vendor registration data with uncertain pre-2013 coverage → not
      accessible.
  * Closed at the gate.
* **Correction to the ledger:** the R25 fishing and cargo placebos test modelled CO₂e only. MarU credits batteries
  only to a manual list plus vessels registered electric, so local battery spillover was not tested by R25.
* **Lead B: a measured ferry outcome.** Notes: `research_notes/Lead B measured ferry outcome/notes.md`.
  * SSB marine fuel sales: no municipal table. Sales are located at the delivery point (SSB Notater 63/2012
    p. 11), county series are suppressed in the three main ferry counties, and there are revision breaks. Closed.
  * SSB 10314 municipal services electricity (2010–23):
    * signal ~5 GWh per electric connection against a 14–45 GWh base;
    * yearly noise SD 3–7 pp, tails to 18;
    * ratio ~2.2–3.6 for 52 electrified municipalities and ~1.1–1.8 for the ITT;
    * risks: meter-holder group (industry vs services), aquaculture shore power, the break between 10314 and 14490.
  * Sentence it would change: "corroborated by national metered electricity" → "by municipal metered electricity
    at contract start". This leaves the headline and the desk-level limit (breadth) unchanged.

### Five-day gate on the UK / census / text proposal (2026-12-04, day 1)
* **Gate 1, UK metered buildings:**
  * NHS ERIC is not reachable from this environment: digital.nhs.uk returns a Cloudflare challenge, and the fetch
    tool gets HTTP 403. Not bypassed. It needs the author's browser.
  * The held DECs substitute: 23,533 English public buildings with ≥ 6 annual metered certificates; robust
    within-building SD of log heating CO2 0.21 (raw 0.43).
  * PSDS: 87 distinct NHS recipients in Phases 3a–4. The project summaries name buildings, so they can be linked.
  * Ratio ≈ 2.4–12 → PASS, conditional on ≥ 150 matched buildings. Plan: `results/revival/R41_PSDS_DEC_PLAN.md`.
  * Grant-free CEF energy-performance-contract trusts: no open list (only scattered notices) → the money-vs-rule
    separation is not available.
  * Novelty: the DESNZ PSDS impact evaluation with quasi-experimental analysis is planned but not found published.
* **Gate 2, eForms:** pivotality is already done (R23/R29). The text audit needs a new fetch of BT-777/BT-540 and
  human double-coding (κ ≥ 0.85), which cannot be done here.
* **Gate 3, census:** COM(2026) 590 lists a finite set of EU acts (recital 63 and Art. 1); with FAR 23.1 and ~15
  US state mandates it comes to ~35 instruments. Feasible in 2–3 weeks.

### R41 — PSDS grants (binding low-carbon heat plus capex) → metered energy of English public buildings (2026-12-04)
* Linkage (r41_psds_dec_link.py; no outcomes read). Summaries parsed per phase: 1: 315, 2: 41, 3a: 149, 3b: 150,
  3c: 208.
  * Fixes F1–F3, all made before outcomes were read: organisation names, streets and places, generic phrases.
  * Hand check of 20 links: all errors came from generic phrases, now dropped.
  * Gate: 223 buildings with ≥ 2 pre and ≥ 1 post years (≥ 150 required) → PASS. 222 used (112 recipients;
    cohorts 2023: 82, 2024: 83, 2026: 57; 63 hospital buildings). 26,660 control buildings.
* **DEC accounting artefact (found, then used post-hoc):** every certificate 2016–2026 converts electricity at a
  fixed 0.55 kgCO2/kWh, against gas 0.194. A heat pump with COP ~3 therefore shows no CO2 benefit in DEC's own
  figures. Metered kWh and CO2 at DESNZ 2025 factors (gas 0.18296; electricity 0.177 + 0.0185) were added.
* Results, log points (SE clustered by recipient):

| Outcome | TWFE uprn + type×year | TWFE uprn + year | CS, no covariates (plan primary) | CS + property type (na_rm) |
|---|---|---|---|---|
| Heating CO2 (fuel), winsorised | −0.208 (0.057) | −0.133 (0.063) | −0.083 (0.090) | −0.338 (0.110) |
| CO2 at 2025 factors, winsorised (post-hoc) | −0.063 (0.031) | −0.013 (0.034) | +0.048 (0.076) | −0.155 (0.095) |

  * Also (TWFE type×year): thermal kWh −0.179 (0.054); electricity kWh +0.083 (0.053); total kWh −0.054 (0.031);
    heating fuel switched off gas +8.5 pp (2.3).
  * Hospitals (63): heating −0.018 (0.082).
  * Event study (TWFE): leads −5..−2 flat relative to each other; year −1 already lower (installation during the
    year before the deadline).
* Reading:
  * On-site fossil heating fuel fell in every specification, from −8% to −29%, significant in three of four.
  * Total emissions at today's factors: −14% to +5%, significant only in the TWFE type×year specification.
  * The pre-specified primary (CS) is undecided. The realised SE (0.06–0.11) is 2–4× the gate's prediction
    (0.015–0.03), because the gate omitted clustering by recipient and the heavy DEC tails.
  * Measured against the proposal's own Gate-1 rule (ratio ≥ 3.5, flat pre-trends), the realised ratio is about 1.5–3
    for fuel and below 1.5 for total CO2 → Gate 1 FAILS in realised terms.

### R42 (Lead B) — metered municipal electricity at ferry contract starts (2026-12-04; script committed before the run)
* Data: SSB 10314 (GWh by municipality and consumer group, 2010–23). Units are stable components of the KLASS
  code-change graph: 348 units, 52 with electrified connections, 72 re-tendered (ITT).
* First reading (TWFE, winsorised logs):
  * services electricity +0.069 (SE 0.023) electrified, +0.074 (0.020) ITT;
  * total +0.036 (0.020); industry +0.002 (0.042);
  * leads flat (−0.014 to +0.002); post ramp +0.02 → +0.14;
  * randomisation inference (B = 2,000) p = 0.005.
* Checks overturn the reading:
  * the placebo of re-tendered municipalities with only non-electrified connections (21) gives services +0.084
    (0.038), the same as electrified;
  * the services level effect is −0.72 GWh (2.63), against an expected ~5–7 GWh (1.38 electric connections per
    treated unit × ~5 GWh, Fjord1 2024).
* Conclusion: municipal metered electricity rises at re-tender dates whether or not the ferry is electric, and not
  by a charger-sized amount. It does NOT corroborate the electrification mechanism. The AIS-modelled ferry result
  stays uncorroborated by measured data. Closed: no re-slicing of 10314.

### Path 1 gate (global carbon-weighted GPP integrity funnel), checkpoints run 2026-12-04
* **CP1 Oxford Climate Policy Monitor 2026: PASS, with corrections.**
  * 135 procurement tools across 39 jurisdictions (page counts), ≤ 250.
  * The proposal's counts were partly wrong: South Africa 0 (not 9), Indonesia 5 (not 11), USA 4 (not 2).
  * The data are per-firm completed survey forms (.docx, X-marked, machine-parsable) in ZIPs on each jurisdiction
    page, not a single CSV.
  * German sample (18 surveys = 6 tools × 3 law firms): field completeness 89–100% (tier, sector, opt-out,
    sanctions, mandatory/voluntary). Several firms code each tool, which gives built-in independent multi-coding.
  * Scores saturate: procurement Ambition = 100 in 19 of 36 scored jurisdictions; Comprehensiveness = 100 almost
    everywhere.
  * Example: the German VgV survey states it "does not … contain any mandatory environmental requirements", yet
    the tool is coded mandatory for national agencies and Germany scores Ambition 100.
* **CP2 MRIO denominator: feasible, but the proposal's route fails.** The OECD GHGFP 2025 expenditure dataflow
  splits final demand only into CONS (all final consumption) and CAP (all capital formation); there is no
  government split. The public footprint must be computed from the ICIO or EXIOBASE tables (EXIOBASE 3.8.2 on
  Zenodo has a government final-consumption column), plus a public GFCF share. No peer-reviewed global estimate
  was found (search level): only WEF/BCG 2022 (15%, consulting) and country studies (Norway, Denmark, Canada,
  Austria, Germany).
* **CP3 eForms: FAILS on pivotality, borderline on text.**
  * 6,641 multi-bid green awards with BT-710/BT-720 in the cleaned frame, against ≥ 15,000 required.
  * Substantive text (> 100 characters): 37% in BT-777 (the green-specific field), 61% in BT-777 or BT-540.
* **CP4 scoop: partly checked.** OxGAP "Procurement for the Planet" (Oct 2026) is qualitative (60+ interviews plus
  CPM tracking), and its key finding 3 calls for better data. There is no carbon-weighted or contract-microdata
  audit, so it is complementary, not a scoop. Further OxGAP papers are announced. The e-mail to the CPM team is
  for the author to send.

### R43 — What makes an EU procurement "green"? Text audit of 600 green-flagged eForms awards (2026-12-04)
* Design (pre-committed, c962a25):
  * random sample of 600 green-flagged awards from the cleaned R23 frame;
  * text fields BT-24, BT-777 and BT-540 fetched from the TED API;
  * two blind model coders (NOT human), fixed codebook; adjudication rule committed in advance.
* Agreement: raw 98.3%, Cohen's κ 0.974. Model coders share priors, so this agreement overstates what independent
  human coders would reach. A human check of a subsample remains to be done.
* **Result (share of green-flagged awards, Wilson 95% CI):**
  * **B, binding environmental requirement: 14.8% (12.2–17.9)**;
  * P, procedural or generic only: 26.3% (23.0–30.0);
  * S, social only: 8.3% (6.4–10.8);
  * N, no usable text: 50.5% (46.5–54.5).
* **Sentence:** about 1 in 7 EU green-flagged awards carries a checkable environmental requirement in the notice. The
  rest are procedural, generic, social, or carry no text.
* By country (n ≥ 15): Slovakia 50%, Poland 23%, Bulgaria 22%, Germany 21%, Czechia 6%, Slovenia 3%. Czechia,
  Bulgaria and Slovenia make up 74% of green awards in the frame. Lithuania flags 76% of its awards green, Czechia
  49%. A high flag rate goes with a low binding share, which supports flags as box-ticking (descriptive).
* Exploratory, binding vs other green (underpowered, as pre-stated): single bid −0.06 (SE 0.07), winner not the
  lowest −0.01 (0.04), premium −0.015 (0.012). Not interpretable.
* Limits:
  * the frame is single-lot awards that passed the R23 cleaning, not all EU green notices;
  * award notices may omit requirements that sit in the tender documents, so B is a lower bound on binding content
    and P/N may include tenders with requirements in the documents.
* Files: `scripts/revival/r43_green_text_audit.py`, `results/revival/r43_green_text_audit.json`,
  `r43_codes_{coder1,coder2,adjudicated}.csv`, `R43_GREEN_TEXT_CODEBOOK.md`.

### R44 — Path 1 build: global carbon-weighted audit of climate-procurement rules (2026-12-04; design R44 + A1, A2)
* **Stage 2, legal audit** (r44a/b): Oxford CPM surveys, 2025 and 2026 editions, 153 ZIPs.
  * Each survey's jurisdiction is taken from its own Q2: multi-country firms' ZIPs appear on several jurisdiction
    pages (e.g. DWF's French survey listed under Poland).
  * Coverage: 185 procurement surveys, 113 tools (108 in force), 31 jurisdictions.
  * Not covered:
    * China: listed tool, but the ZIP holds only a scoping form;
    * Türkiye: no files;
    * Nigeria and Rwanda: legacy .doc;
    * Argentina, Thailand, Tanzania, Russia: no procurement survey found.
  * Inter-firm agreement (53 tools with ≥ 2 firms): α = 0.37 on required environmental content, 0.44 numeric,
    0.40 mandatory application, 0.15 implementation evidence. Law firms disagree on what the same law requires.
  * Of in-force tools: 74–80% apply mandatorily; 44–55% require any environmental content; 15–23% are numeric.
  * **Checkbox inflation: 51% of mandatory-applying tools require no environmental content** (Germany's VgV type).
* **Stage 1, denominator** (r44c, EXIOBASE 3.9.6 2022):
  * Public procurement = government final consumption + public share of GFCF (IMF ICSD 2015–19).
  * **7.82–7.90 Gt CO2e (16.2–16.4% of the 48.3 Gt global footprint); construction-weighted upper 8.56 Gt (17.7%).**
    Consumption and production totals reconcile (48.28 vs 48.33 Gt).
  * China = 45.6% of global procurement emissions.
  * Product groups (exact first-tier decomposition): construction 35.5%, other 23.8%, public-sector direct 13.3%,
    vehicles and fuel 8.9%, electricity and heat 7.4%, equipment 6.2%, food 4.8%.
  * No F-gases or LULUCF. A second MRIO (GLORIA) needs an IELab account.
* **Carbon-weighted coverage** (r44d; tier split from OECD SNG-WOFI shares; three scenarios):

| Layer | Lower | Central | Upper |
|---|---|---|---|
| Any rule on paper | 31.7% | 38.0% | 38.0% |
| Applies mandatorily | 21.4% | 23.5% | 28.5% |
| Required environmental content, scope-weighted (A2) | 3.2% | **8.1%** | 24.4% |
| Numeric requirement, scope-weighted (A2) | 1.9% | **6.1%** | 13.0% |
| Tool-presence numeric (before A2; overstated) | 12.8% | 18.0% | 22.9% |

  * Cannot tell:
    * China 45.6% (rule listed; survey not in the dataset);
    * jurisdictions inside EXIOBASE RoW regions 12.5% (11 CPM jurisdictions; GLORIA needed);
    * among numeric coverage, only the EU CVD and EED have measured ex-ante baselines (atlas).
  * Limits: the scope codes are a single coder's (flagged); the BR (broad) scope drives the lower–upper width;
    California is weighted by an assumed 14% GDP share.

### R44 — Fresh code review (10 defects) fixed, and the funnel re-reported (2026-12-04)
* Defects fixed:
  * #1 in-force decided per tool by scenario threshold;
  * #2 public-sector direct weights additive across V and B scopes;
  * #3 tier rules as documented;
  * #4 firm identity from survey Q1, first distinctive word plus alias, byte-identical copies dropped (20 files);
  * #5 relative Wayback links stripped; different legal numbers never merged by word overlap;
  * #6 auto-numbered survey excluded (logged);
  * #7 audit shares computed with one scenario throughout;
  * #8 unknown-baseline band valued in Gt; 50% sub-national fallback regions listed;
  * #9 F-gases added (SF6 × 23,500; HFC and PFC in CO2-eq), peat decay excluded;
  * #10 purchases among public-service sectors booked under "other".
* Still not implemented: the A1 lower-scenario sector exclusion (needs COFOG shares); the narrative-confirmed layer.
* Input anomaly: EXIOBASE gives US public services 735 Mt of direct emissions, ~10× peers. A sensitivity caps it at
  the peer median.
* **Denominator (corrected): 8.13–8.21 Gt (16.4–16.6% of 49.5 Gt); construction-weighted upper 8.88 Gt (17.9%).**
  China 44.9%.
* **Corrected funnel** (lower / central / upper; % of world | % of assessed):

| Layer | Lower | Central | Upper |
|---|---|---|---|
| Paper | 23.5 \| 57.0 | 38.5 \| 93.7 | 38.5 \| 93.7 |
| Mandatory | 21.6 \| 52.6 | 28.6 \| 69.6 | 28.6 \| 69.6 |
| Required content, scope-weighted | 3.4 \| 8.2 | 10.8 \| 26.3 | 27.1 \| 65.9 |
| Numeric, scope-weighted | 1.9 \| 4.5 | 8.2 \| 20.0 | 18.7 \| 45.5 |

  * Assessed = 41.1% of world. Not assessed: China 44.9% (no survey), RoW 12.7%, Türkiye 0.5%, outside the frame
    0.7%.
  * Central sensitivities (% of assessed):
    * without public-sector direct emissions: numeric 14.8, required 20.4;
    * US public-direct capped: numeric 18.3, required 23.8.
  * **Unknown-baseline band Z (central): 0.50 of 0.67 Gt numeric coverage (74%) is under rules with no measured
    ex-ante baseline.**
* **Inter-firm agreement:**
  * all 62 multi-firm tools: α 0.36 required, 0.34 numeric, 0.49 mandatory;
  * robust subset (33 tools: exact statute match, substantive answers from every firm): α 0.79 mandatory, but
    0.14 required (64% raw agreement) and 0.30 numeric.
  * So firms agree that a law applies but disagree on whether it requires anything environmental. This is real
    legal ambiguity, not a matching artefact. Typical splits are "may include" vs "must include" (Egypt, Law
    182/2018), and planning obligations such as France's SPASER and Brazil's sustainable logistics plans.
* Checkbox inflation (consistent scenarios): 37% (upper) – 53% (lower) of mandatory-applying tools require no
  environmental content.
* **Denominator sensitivity: China's public-investment boundary.**
  * IMF ICSD gives China a 36.5% general-government share of GFCF, against a median of 16.1% for other regions.
  * With China's share at 0.40 / 0.30 / 0.20 / 0.10: world procurement 8.36 / 7.68 / 6.99 / 6.30 Gt, and China's share
    of it 46.5 / 41.7 / 36.0 / 29.0%.
  * Excluding China: 4.47 Gt, 12.4% of the non-China footprint.
  * The headline denominator is therefore a range, **6.3–8.9 Gt**, across the China boundary and the
    construction-weighted upper bound.
* Second MRIO: OECD ICIO downloads return HTTP 403 here, and GLORIA needs an IELab account. The RoW slice (12.7%)
  waits on the author.
* **Narrative-confirmed layer** (design element; codebook `R44_NARRATIVE_CODEBOOK.md`):
  * 93 in-force surveys that tick "Required", covering 65 tools, coded by two blind model coders (agreement 96.8%,
    κ 0.94; model coders, disclosed).
  * Adjudicated: M (obliges buyers) 63 (68%), U 11, A 10, P 9. So 32% of "Required" ticks rest on plans,
    permissions or unclear text.
  * Tools: 40–43 of 65 are confirmed.
  * Carbon-weighted, scope-weighted narrative layer (lower / central / upper, % of assessed): **6.8 / 21.3 / 56.0**,
    against 8.2 / 26.3 / 65.9 for the checkbox "required" layer.
* **China primary-statute supplement** (separate row; official texts verified and saved; single coder; codes in
  `results/revival/r44_china_supplement_codes.csv`, notes in
  `research_notes/China green public procurement statutes/`):
  * Instruments:
    * Energy-saving catalogue 财库〔2019〕19号: 17 ★ mandatory items (PCs, printers, monitors, ACs, water heaters,
      lamps, TVs, sanitary ware);
    * Eco-label catalogue 财库〔2019〕18号: preferential only;
    * NEV circular 财办库〔2024〕269号: ≥ 30% of official-car purchases, "原则上" (in principle);
    * Green building materials 财库〔2024〕36号: mandatory only in a named list of 101 cities/districts, buildings
      only;
    * Government Procurement Law Art. 9 / Regulation Art. 6: general goals;
    * **Tendering and Bidding Law: no green requirement at all**, and it governs most public infrastructure works.
  * China coverage, scope-weighted (lower / central / upper, % of China procurement emissions): required
    5.3 / 18.9 / 26.6; numeric 1.4 / 15.1 / 22.7.
  * Assumption: the green-building-materials coverage fraction (0.05 / 0.15 / 0.40 of sub-national public
    construction) has no official split, and is flagged as assumed.
  * Headroom: the NEV floor (30%) sat below China's national retail NEV share (51.1% in July 2024, snippet), so it is
    likely slack. To be verified.
  * **Assessed incl. China = 86% of world procurement emissions.** Central (lower–upper):
    * narrative-confirmed 20.1% (6.0–40.7);
    * numeric 17.4% (2.9–33.6) of assessed incl. China;
    * world shares 17.3% and 15.0%.
  * Official statistics: 2025 government procurement 3.32 trillion yuan; energy- and water-saving products 38.5 bn
    yuan (90.9% of those categories); eco-label 81.3 bn yuan (87.4%); green building materials 380 bn yuan across
    1,080 projects.
* **R44e — RoW jurisdictions resolved without GLORIA or ICIO** (IELab registration e-mail never arrived; the OECD
  website and ICIO files sit behind a Cloudflare challenge, even in a browser, which was not bypassed):
  * Source: the OECD GHG Footprints 2025 edition through the open SDMX API (consumption and capital-formation
    footprints by product, 2022).
  * Calibration on the 44 EXIOBASE countries: k_gov = EXIOBASE government-consumption footprint / OECD O–Q
    consumption footprint (median 1.22, IQR 0.91–1.52); k_cap = 0.88 (0.75–1.04).
  * **Two-model cross-check** on the 44 countries: the OECD-based procurement estimate differs from EXIOBASE by a
    median 20% (IQR −19% to +22%); world sums agree (ratio 1.01).
  * Now resolved: ARG, CHL, COL, CRI, EGY, NGA, SAU, ARE, SGP, VNM, PHL, THA (527 Mt). KEN, ETH, RWA, TZA are absent
    from the OECD data and stay in the RoW remainder.
  * Denominators (% of world procurement emissions): assessed 46.0; China 44.9 (statute supplement); unsurveyed
    TR/ARG/THA/NGA 2.0; RoW remainder (non-CPM countries plus KEN/ETH/RWA/TZA) 6.2; outside the frame CH/NO/TW 0.7.
  * **Funnel, central (lower–upper), % of assessed:**
    * paper 94.4;
    * mandatory 72.8;
    * required, scope-weighted 26.2 (7.7–66.8);
    * narrative-confirmed 21.6 (6.5–57.4);
    * numeric 20.1 (4.4–47.5).
  * Including China: narrative-confirmed 20.3 (5.9–42.2), numeric 17.6 (2.9–35.3), of 91% of world procurement
    emissions.
  * Z (central): 0.58 of 0.75 Gt numeric coverage has no measured ex-ante baseline.
* **Figure (R44f):** `results/revival/figures/fig_funnel.{png,svg}`.
  * Panel a: world procurement emissions by evidence status.
  * Panel b: coverage layers, central scenario with lower–upper ranges, tracker-assessed vs adding China; the
    no-baseline share is annotated.
  * The caption must give the 6.3–8.9 Gt denominator range across China's public-investment boundary.
* **China single-coder judgements resolved:**
  * **Statute codes:** a blind second coder, reading the saved official texts, agreed on all 28 shared decisions
    (7 instruments × mandatory, required, numeric, scope), including the 原则上 softener on the NEV circular
    (`r44_china_codes_agreement.json`).
  * **Green-building-materials coverage is now data-based** (r44g). It replaces the assumed 5/15/40%:
    * official cumulative green-material purchases are 380 bn yuan (CNCA/SAMR 2026-08-20; 1,080 projects, 101
      cities), annualised to 65–238 bn yuan/yr;
    * EXIOBASE public-construction material purchases are ~3.1 tn yuan/yr (public construction demand 1.48 tn EUR ×
      materials input coefficient 0.298 × 7.08 CNY/EUR);
    * **coverage fraction 2.1% / 4.0% / 7.6%**, applied to China's construction group, both tiers.
  * **China supplement, updated:** narrative-confirmed 5.0 / 17.0 / 19.8%, numeric 1.2 / 13.1 / 15.9% of China's
    procurement emissions.
  * Including China (91% of world): narrative-confirmed 19.4% central (5.8–38.8), numeric 16.7% (2.8–31.9).
* **R44h — Second MRIO: OECD ICIO 2025 extended tables (2022), uploaded by the author.**
  * Emissions: OECD GHGFP production-based GHG by country × industry (SDMX). China and Mexico emissions are split
    across their processing and non-processing blocks by output. Regional remainder blocks and the RoW (3.7% of
    world output) take world-average industry intensities, flagged.
  * Consistency: consumption total 46.4 Gt ≈ production 42.5 Gt + households' direct 3.9 Gt.
  * **Public procurement 7.40 Gt (16.0% of footprint)**, against EXIOBASE 8.13 Gt (16.4%).
  * Per-country cross-check on 44 countries: median absolute difference 15% (IQR −19% to +3%); sum ratio
    ICIO/EXIOBASE 0.88.
  * **The US is the outlier: 732 Mt (ICIO) vs 1,283 Mt (EXIOBASE).** Public-sector direct emissions are 7.7% of US
    procurement in ICIO vs 57% in EXIOBASE. This confirms the code review's EXIOBASE anomaly; ICIO's world
    public-direct share is 4.8% vs 12.1%.
  * China agrees (3.49 vs 3.65 Gt). ICIO resolves Kenya.
  * **Funnel on ICIO** (central, % of assessed; incl. China in brackets):
    * narrative-confirmed 18.1 (17.5);
    * numeric 16.8 (11.1);
    * the EXIOBASE equivalents are 21.6 (19.4) and 20.1 (16.7).
  * **Two-model envelope (incl. China, ~91% of world):** narrative-confirmed 17.5–19.4%, numeric 11.1–16.7%
    (central); scenario bounds 5.8–38.8% and 2.8–31.9%.
  * Files: `scripts/revival/r44h_icio_footprint.py`, `results/revival/r44h_icio_footprint.{csv,json}`,
    `r44d_carbon_coverage_icio.json` (`MRIO=icio`).
* **R44 desk review (fresh-context reviewer; package = R44 memo sections, R43, case illustrations, design doc,
  funnel figure, draft disclosure; results assumed true).**
  * **Verdict: borderline, leaning decline — ~25–30% sent out as submitted; 35–40% as an *Analysis* with fixes;
    <15% as an *Article*.** Question judged big and new (8 Gt, ~1/6 of global footprint; first carbon-weighted
    audit of what rules require).
  * **Biggest decline reason:** headline range too wide to be a finding (numeric 2.8–31.9%, narrative 5.8–38.8%
    incl. China), and the width is driven by analyst choices — single-coder product scope with an arbitrary
    "broad" valuation, a source instrument with α = 0.14 on env_required, a China supplement (45% of denominator)
    read by the author, model coders with no human check. "Locked before analysis" buys nothing when dated with the
    analysis and carrying a post-hoc amendment. Coverage ≠ delivery.
  * **Fixes ranked:** (1) rule-by-rule human product-scope coding of all in-force tools (two coders, ≥1 procurement
    lawyer), drop the "broad" scenario valuation, decompose the residual range by source; target ±5 pt or make
    ambiguity the headline (3–5 weeks). (2) Human double-coding of narrative layer and ~150 of 600 EU awards;
    Chinese procurement-law expert sign-off on the China supplement (3–6 weeks). (3) "Binds beyond current
    practice" layer for the 10–15 rules carrying most numeric coverage (threshold vs pre-rule practice, cf. China
    NEV 30% floor vs ~51% market) — turns the Z band into the result (4–8 weeks).
  * **Housekeeping:** PREPRINT_DISCLOSURE.md describes a different paper — rewrite; make ICIO (or US-capped)
    primary given the US public-direct anomaly; state the denominator (6.3–8.9 Gt) consistently.
  * **Figure:** right shape, but mixed denominators and very wide bars advertise the weakness; panel a title
    (8.1–8.9) conflicts with text (6.3–8.9) and labels collide. Proposed redraw: one funnel in absolute Gt from
    ~8 Gt to "numeric with measured baseline" (~0.2 Gt, ~2%), with China/unassessed as stacked segments.
  * **Framing:** Analysis, not Article; promote the EU tender-text audit (1 in 7 green-flagged awards checkable)
    to a main-text second leg. Suggested title: "Climate rules cover most public procurement emissions on paper
    but bind little of them".

## R45 — Statute-text recoding (answers the R44 desk review; supersedes the R44 survey-checkbox layers; China and the last layer are superseded by R46 below)
* **Diagnosis** (one-at-a-time swing, ICIO central; `KNOBS` in r44d): the R44 range came from the valuation of the
  "broad" product scope (numeric 13.8–42.9%, required 15.5–67.1%). The firm-majority threshold pulled numeric down
  to 8.5%. Every other choice moved results ≤ ±3 pt.
* **Protocol** `results/revival/R45_STATUTE_CODING_PROTOCOL.md`, committed 2026-12-04 18:07 UTC (173a2f7) before any
  statute was retrieved.
  * Reference date 2025-12-31.
  * Codes taken from each tool's own legal text: in force, binding on buyers, environmental requirement, numeric,
    explicit product groups, tiers.
  * A verbatim quote is required for every 1.
  * Coder interval pre-specified: lower = both coders, upper = either coder.
  * R44 design doc relabelled as a dated design, not a preregistration; A2 marked post hoc.
* **Coding:** 107 tools.
  * Coder A retrieved official texts and saved verbatim excerpts (`research_notes/R45 statute coding/excerpts/`).
    Coder B coded blind from those excerpts. Both are model coders; disclosed.
  * Primary text found for 94 tools; 13 not found (mostly Australia, where sites blocked access; none bypassed),
    reported as unverified.
  * Agreement (93 tools with text, in force):
    * in force / binding: 100%, κ 1.00;
    * env requirement: 97.8%, κ 0.95;
    * numeric: 98.9%, κ 0.97;
    * scope groups: κ 0.82–1.00.
  * Caveat: coder B reads coder A's excerpt selection, so agreement measures consistent reading, not independent
    retrieval.
  * 11 disagreements adjudicated with reasons (`r45_adjudications.csv`).
* **Status changes the trackers missed (not in force on 2025-12-31):**
  * US EPA/GSA low-embodied-carbon materials: funds rescinded by P.L. 119-21;
  * California ACF 2025 amendments: from 2026-09-10 (sensitivity with the base rule in force: numeric +0.4 pt);
  * Colombia standard tender documents 2025: from 2026-02-16;
  * Poland State Purchasing Policy: from 2026-04-25;
  * South Africa PPA 2024: never commenced.
  * Separately, US EO 14057 was revoked on 2025-01-20.
* **Tracker vs statute** (88 tools with text and in force; `r45_tracker_vs_statute.json`): of the law-firm survey
  ticks, statute text confirms:
  * 55% of "requires environmental content";
  * 52% of "numeric";
  * 72% of "mandatory".
* **Denominator** (`r45_denominator.json`, used everywhere): 7.4 Gt CO2e, 16% of the 46.4 Gt global consumption
  footprint (OECD ICIO 2022, primary).
  * Range 6.1–8.9 Gt across: EXIOBASE 8.13; incl. PPP 7.49; EXIOBASE construction-weighted 8.88; China's public
    GFCF share at the other-country median 6.13 or at 0.40, 7.64.
  * China is 47% of the primary.
* **Funnel** (ICIO primary; `r45_statute_coverage.json`; figure `fig_funnel_gt.png`), on assessed jurisdictions
  (41% of world) plus China (47%):

| Layer | Gt | % of world | % of assessed + China | Coder interval |
|---|---|---|---|---|
| Rule listed and in force | 5.14 | 69.4 | 78.6 | — |
| Binds public buyers | 2.22 | 29.9 | 33.9 | 31.3–34.9 |
| Requires environmental content | 1.43 | 19.3 | 21.9 | 19.3–24.1 |
| Numeric requirement | 0.58 | 7.9 | 8.9 | 6.5–10.6 |
| Numeric threshold above pre-rule practice | 0.19 | 2.5 | 2.9 | — |

  * EXIOBASE (sensitivity), on the same base: env 21.3%, numeric 11.7% (5.9–14.5), above practice 2.5%.
  * One-at-a-time sensitivities (fleet/building split of public direct emissions 0.3/0.7, sub-national fallback
    0.3/0.7, PPP boundary, California base rule): each ≤ 0.4 pt.
  * The R44 range (2.8–31.9% numeric) is gone because the "broad" scope valuation is gone.
* **Numeric coverage by baseline verdict** (0.58 Gt; `baselines.csv`, `baselines2.csv`, mapped in
  `r45_binds_beyond_practice.csv`):
  * binds beyond practice, 0.19 Gt:
    * EU Clean Vehicles Directive;
    * EED Art. 6 public-building renovation;
    * Italy CAM (vehicles, equipment, food);
    * US ENERGY STAR/FEMP;
    * India BEE star thresholds;
    * Japan government-building energy standard;
    * Colombia 30% EV;
  * partly, 0.13 Gt: EED Art. 7, Japan Green Purchasing Act, AVV Klima, Canada embodied carbon, UK GBS, Danish
    transpositions;
  * slack, 0.14 Gt: China's NEV 30% floor (market 41–48%) and star list (72–92% already compliant);
  * unknown, 0.13 Gt.
* **Delivery:** about 2.5% of world public-procurement emissions sit under a numeric rule whose threshold is above
  documented pre-rule practice. That is an upper bound on what the rules can force, not measured delivery.
  * Several baselines are market proxies or post-rule compliance figures, and some came via search summaries, so
    they must be re-checked before citation.
* **Human validation:** sheet of 40 tools (30 random, 10 top-numeric) and guide in `results/revival/`. Pending; it
  must be done by the author. Results labelled "model-coded, human validation pending".
* **Scripts:** r45a_merge_codes, r45b_statute_coverage, r45c_denominator, r45d_human_validation,
  r45e_tracker_vs_statute, r45f_funnel_figure.
* **Bug fixed in r45b:** product groups across tools in a cell were combined by max of weights. That made the
  fleet/building split non-monotone. They are now combined as a union of groups before weighting.
* **R45 desk review (fresh-context reviewer; package = R45 memo section, R43 tender-text leg, protocol with review
  history removed, Gt funnel; results assumed true).**
  * **Verdict: borderline, leaning decline as it stands.**
    * About 30% chance of being sent out as an Analysis now; 55–60% with fixes.
    * 5–10% as an Article: no causal or delivery result.
    * Judged a conditionally genuine NS result: public procurement is 16% of the global footprint, and only ~2.5% of
      it sits under binding, numeric, above-practice rules.
    * The tracker-vs-statute gap (52–72% confirmed) has reach beyond procurement.
  * **Biggest decline reason:** the headline is not citable on our own account. The codes are model-coded and human
    validation is pending. Coder B read coder A's excerpts. The final layer rests on baselines that are partly market
    proxies or search summaries, with no interval. Close second: China (47% of the denominator) is coded outside the
    protocol and drives the drop from 5.14 to 2.22 Gt.
  * **Fixes ranked:**
    1. Human validation by legally competent coders, including at least one coder beyond the author who retrieves
       the texts independently. Bring China under the protocol. Propagate human κ into the funnel. (2–4 weeks)
    2. Harden the above-practice layer: primary-sourced pre-rule baselines, a pre-stated verdict rule, and the layer
       reported as an interval (binds only to binds+partly+unknown, about 0.19–0.45 Gt). Drop search-summary
       sources. (3–6 weeks)
    3. Close the frame and the claims:
       * resolve or bound the 13 unverified tools;
       * report with and without China;
       * integrate the EU tender-text leg or cut it to a box;
       * call it an "upper bound on what rules can force", never "delivery". (1–3 weeks)
  * **Figure:** carries the paper. Best change: tracker-coded coverage as ghost bars beside the statute bars, with
    the last bar split into binds / partly / slack / unknown.
  * **Title suggested:** "Climate procurement rules bind a small fraction of public-procurement emissions".

## R46 — Protocol amendment 1: independent coder, China inside the protocol, last layer as a range, monitored compliance (2026-12-05)
Supersedes the R45 numbers for China, for the "numeric" layer including China, and for the last layer. Layers
excluding China are unchanged to three decimals. Every step below was written into the protocol and committed
before it ran (commits bc3b7be, e35b72b, 0ae866a, e527439). All are post hoc relative to R45 and say so.

### Funnel (OECD ICIO 2022, central codes; world public-procurement emissions 7.40 Gt)
| Layer | Gt incl. China | % of world | Gt excl. China | China alone |
|---|---|---|---|---|
| Rule listed and in force | 5.14 | 69.4 | 1.65 | 3.49 |
| Rule binds public buyers | 5.11 | 69.1 | 1.62 | 3.49 |
| Rule requires environmental content | 1.39 | 18.8 | 0.84 | 0.56 |
| Requirement is numeric | 0.93 | 12.6 | 0.37 | 0.56 |
| Numeric and above pre-rule practice ("binds") | 0.12 | 1.6 | 0.12 | 0 |
| … plus "partly" | 0.61 | 8.2 | 0.23 | 0.38 |
| … plus "no baseline found" | 0.79 | 10.7 | 0.37 | 0.42 |

* Slack (outside all three): 0.14 Gt, all of it China's 30% new-energy-vehicle floor (market 31.6% in 2023).
* Coder A/B interval, incl. China: environmental 1.39–1.47; numeric 0.93–0.97.
* EXIOBASE, last layer: 0.14 / 0.38 / 0.57 Gt.
* Verdict thresholds 0.5 and 0.9 in place of 0.75: "binds" 0.119 and 0.127 Gt.
* The 14 tools with no text found (the frame has 14, not 13), coded as the law-firm majority coded them:
  environmental 1.45, numeric 0.96.
* Every layer is an upper bound: a rule naming a few products is credited with its whole product group.

### What changed for China (9 instruments, two coders, 2 adjudicated fields)
* Binding: 3.49 Gt (was 0.59). The general procurement laws bind buyers, and the protocol's binding layer has no
  product scope. The old supplement counted only groups with an environmental rule.
* Numeric: 0.56 Gt (was 0.21). Both coders read the mandatory energy-saving list (17 starred items, Grade-2
  efficiency) as a numeric requirement on equipment.
* Both coders coded the vehicle notice 1/1/1 although its floors are "in principle" (原则上); the stricter reading
  gives 0 and removes 0.14 Gt from the environmental and numeric layers.
* Green building materials: 101 pilot areas; counted at 4% of sub-national construction (2.1–7.6%).

### Independent-retrieval coder C (25 tools; found and read the texts itself)
| Set | binding (% / κ) | environmental (% / κ) | numeric (% / κ) |
|---|---|---|---|
| 15 random | 86.7 / 0.73 | 93.3 / 0.82 | 93.3 / 0.63 |
| 10 top numeric | 100 / undefined | 90 / 0.00 | 80 / 0.00 |
| all 25 | 92.0 / 0.80 | 92.0 / 0.84 | 88.0 / 0.76 |

* Coders A and B, who shared excerpts, had κ 0.95–1.0. Agreement falls when retrieval is independent.
* Code differences on india#1, germany#2 and france#2 share one cause: whether an implementing or referenced text
  (GFR rule 173, AVV Klima, Energy Code L. 234-1) is part of the listed tool. The protocol does not settle this.
  Adjudicated codes were not changed, as committed.
* Substituting coder C's codes for those 25 tools: environmental 1.44, numeric 0.95 Gt (incl. China).
* **Pre-specified propagation: not usable as an interval.** Numeric 0.00–0.33 Gt excl. China (0.00–0.83 incl.),
  which excludes the central value (0.37; 0.93). The "missed 1" rate rests on 1 of 2 numeric tools in the random
  sample. A post hoc variant on all 25 tools also excludes the central value (upper 0.36; 0.90). Reported as is.
* Coder C could not reach chile#5 (official site blocked).

### Baselines re-sourced, verdict rule applied (41 research rows; checker re-opened every source)
* Checker: 51 of 73 checks confirmed, 13 mismatches (dates; two baselines not before their rule; one misquote),
  9 could not be opened.
* Only 12 of 41 rows have a pre-rule figure from an accepted primary source.
* By the pre-stated rule, these left "binds" for "no baseline found": US ENERGY STAR/FEMP (earliest figure is
  2008, after the 2005 rule), India (no accepted source), Colombia, Canada, Germany (figure on another metric),
  Japan's Green Purchasing policy (first figures are FY2001, after adoption).
* "Binds" now holds: the Clean Vehicles Directive (public purchases 2009–15: 4.7% cars, 0.4% vans, 1.7% buses,
  0.07% trucks, against 17.6–45% targets); EU public-building renovation at sub-national level (0.2% a year against
  3%, market proxy); Italy's CAM for vehicles and food (19 of 34 and 50 of 85 capitals applied all criteria in
  2015); Japan's government-building standard (16.2% of designs met it, market proxy).

### Monitored compliance of rules that bind or partly bind (descriptive; official monitoring only)
| Status | "binds" Gt | "partly" Gt |
|---|---|---|
| met | 0.004 | 0 |
| part-met | 0.038 | 0.032 |
| not moved | 0 | 0.383 |
| unmonitored | 0.031 | 0 |
| too recent (< 12 months) | 0.048 | 0.073 |

* Met: Germany's federal administration under the Clean Vehicles Directive (Drucksache 21/6828; no shares given).
* Part-met: Italy's CAM (77.5% of cases applied criteria at least in part, 2023); Japan's building standard
  (18 of 24 classifiable buildings; 62 not classifiable); Baden-Württemberg (buses 44.7% against 45%).
* Not moved: China's energy-saving list (90.1% certified in 2018, 85.7% in 2020).
* Unmonitored: the Clean Vehicles Directive outside Germany; the Commission's compilation is due 18 April 2027.
* Reading: official monitoring documents full compliance for 0.004 Gt, 0.05% of public-procurement emissions.
  This is what monitoring shows, not what was delivered: most bound emissions have no published monitoring yet.

### Independent re-creation
The checker recomputed every layer, class and status from the exported cell table and the code files with its own
script, without reading r45b. No difference above 0.0005 Gt; κ values match; every number on the figure matches.
Its one assumption: the first layer counts in-force tools only (all listed tools would give 5.47 Gt).

### Causal test: none ran
* Public versus private buyers under the Clean Vehicles Directive: no open source in 17 countries splits
  registrations by public owner and fuel before 2021. Closed at the data gate.
* Norway's zero-emission vehicle requirement on municipal fleets (R46 gate, pre-rule years only): leased vehicles
  excluded, cars and vans not separable, 2023 carried forward, definition break in 2024; placebo slope SE 0.32.
  Closed at the gate.
* What would lift the limit: paid custom tables by holder sector and fuel (KBA, Trafikanalys, SSB, DST, CBS); the
  Commission's 2027 compilation; DFØ purchase reports under FOR-2022-12-20-2384.

### Still open
* Human validation (40-tool sheet) and a legally trained second coder. All three coders are models.
* The tool-boundary rule (is an implementing text part of the tool?) needs a decision before human coding.
* Figure: `results/revival/figures/fig_funnel_gt.png` (two panels; tracker values as outlined bars).

### R46 desk review (fresh-context reviewer, 2026-12-05; package = R46 audit as configuration A, plus A with the
### tender-text audit, the pre-registered cost test and the ferry quasi-experiment as configuration B)
* **Verdict:** A borderline, leaning decline: sent to review 15% as an Analysis, 4% as an Article. B decline: 5% and
  7% ("reads as a project archive"). Advice: A as an Analysis. "No feasible change gets this to an Article"
  (15% or less even after every fix).
* **New result, if it holds:** 7.4 Gt → 5.1 under a binding rule → 0.93 numeric → 0.12 above prior practice → 0.004
  shown as met.
* **Biggest reason to decline:** the measurement is unvalidated. No human coded any tool; the last two layers rest on
  12 of 41 baseline rows with 13 of 73 source checks mismatched.
* **Law-firm codes do not validate the model codes** (firms agree at α = 0.14; statute confirms 52–72% of ticks).
* **Minimum to make the numbers citable:** fix the tool-boundary rule; two humans independent of the author, with
  legal and language competence, code from self-retrieved texts every tool in the numeric layer plus the random 30;
  human check of every baseline and compliance row. Author-only validation from coder A's excerpts is not enough.
* **Ranked changes (probability as an Analysis after each):** human validation (30%); repair layers 5–6 (38%);
  reframe (42%); procurement-law and input-output co-authors plus one in-frame metered outcome case (45–50%).
* **Defects it found, all accepted:**
  * Germany coded "met" with no shares, and Italy "part-met" on a looser measure: both violate the protocol's
    definitions (fixed: new status "reported, not comparable", commit 353b65a);
  * "every layer is an upper bound" is wrong: untexted tools are coded zero and jurisdictions outside the frame
    (Norway) are missing;
  * the binding layer is mostly China's general procurement law, so the 69% → 19% drop is partly definitional;
  * excluding China, statute coding finds more environmental coverage than the law firms (0.84 vs 0.59 Gt), which
    cuts against "trackers overstate";
  * China's energy-saving list dates from 2007, so "not moved" misdescribes a mature rule;
  * the denominator needs the WEF/BCG 2022 comparison; 88 vs 93 tools is unexplained;
  * protocol and amendments are one day apart, so "pre-specified" means hours.
* Note on the three reviews so far (35–40%, 30%, 15%): different reviewers, and each package disclosed more
  weaknesses than the last. Read them as a 15–30% band, not a trend.

## R47–R54 — Direction search for an outcome result (2026-12-05)
Report: `reports/Directions for a procurement Article.md` (five unseeded researchers; 16 ranked directions). Each
direction below was gated on pre-rule or outcome-masked data before any estimate. Plans and results are in
`results/revival/R49…R54_*.md`; every failure is in `FAILURES.md` with what would lift it.
| Direction | Outcome |
|---|---|
| R47 Italian waste re-tendering → recycling | Gate failed (695 municipalities matched; biased placebo). Parked: needs the regulator's operator registry. |
| R48 France's pesticide ban for public bodies → streams | Parked: public use was 0.4% of tonnage; expected effect near the detection limit. |
| R49 Street-light switch-off × tariff eligibility | Gate passed; estimate refuted by its placebo line (+7.1 vs +6.8 points) and local test (+0.4, SE 2.5). |
| R50 Same question, contract-renewal timing | Outcome-blind phase failed all four stop rules (contract date for 2.9% of communes). |
| R51 Same question, realised price | Outcome-blind phase failed (metered data exclude street lighting). Limit now treated as real. |
| R52 EU wastewater upgrades → river quality | Phase 1 incomplete: EEA servers down; retry scheduled. Prior-work search found no European comparison design. |
| R53 Switch-off → night road casualties | First gate failed in substance (placebo +0.15; badly worded bar). Redesigned gate R53b running. |
| R54 US electric school-bus lottery (2022) | **Clean result**, independently re-created: about 80% of selected districts have electric buses in service against 8% of losers; no crowding out of other funds. Delivery only. |
Pattern across failures (about 40 in the log): the link from a purchase to the physical thing bought is not public;
public buyers are a small share of the pressure; binding rules above practice are rare and uniform; few treated
units survive matching. The two designs that worked (Norwegian ferries, the bus lottery) have a sole public buyer,
an asset tracked by an outside system, and timing set by contract expiry or by lottery.

### R46 repairs after the desk review (2026-12-05; supersedes the last-layer and compliance numbers in R46 above)
* One reading of "before the rule was adopted" is now applied to every baseline: it must predate the first binding
  version of the same numeric requirement (protocol, clarification of 2026-12-05). UK paper and China's
  energy-saving list move to "no baseline found"; EU building renovation is "binds" for both tiers.
* Last layer (ICIO, central codes, Gt incl. China; numeric layer 0.93): binds 0.155 (2.1% of world); partly 0.045;
  no baseline found 0.593; slack 0.137. Nested: 0.155 / 0.200 / 0.793.
* Monitored compliance of the 0.200 Gt that binds or partly binds: met 0; part-met 0.032; reported but not on the
  rule's measure 0.016; unmonitored 0.031; rule under 12 months old 0.121. No emissions sit under a rule that
  official monitoring shows to be met on the rule's own measure.
* Baseline table: 13 mismatches corrected at the primary documents; dates verified for 29 of 41 rows (not verified:
  UK standards other than food, India, Colombia, France).
* By product group (Gt, world total / numeric / binds): construction 2.69 / 0.07 / 0.01; other 2.37 / 0.08 / 0;
  equipment 0.71 / 0.48 / 0; electricity and heat 0.61 / 0.07 / 0.05; vehicles and fuel 0.37 / 0.16 / 0.03;
  public direct 0.35 / 0.07 / 0.04; food 0.31 / 0.01 / 0.002. Construction is 36% of procurement emissions and has
  0.4% of them under a rule that binds above practice.
* 88 vs 93 tools: the tracker comparison also drops five tools not in force on the reference date.
* Denominator benchmark: the WEF/BCG 2022 report could not be opened (blocked); a search summary gives "roughly
  15%" and 7.5 Gt, not verified. Peer-reviewed, abstracts only: Hertwich and Peters 2009, government consumption
  10% of global greenhouse gases.
* Figure redrawn: law-firm bars shown without China; "reported, not on the rule's measure" as its own segment.
* Still to do in the text: lead with the figures excluding China; describe the first two layers as "a listed
  instrument exists / is binding law", not as climate rules; replace "upper bound" with the two-sided statement.

## R54–R62 — Unified-Article attempt: bus lottery plus wastewater (2026-12-05; plan `results/revival/R56_UNIFIED_ARTICLE_PLAN.md`)
| Link | Case | Outcome |
|---|---|---|
| Additionality | US electric school-bus lottery 2022 (R54b) | **Clean, randomised, re-created:** 84.0% of 368 selected districts have a bus delivered or operating by end-2025 against 8.0% of 917 losers; +4.82 buses per district (SE 0.52); no crowding out (−0.09, SE 0.09). Balance borderline (p 0.09; randomisation p 0.52). |
| Completion | Same | 13% of electric awards produced no bus (17% in the smallest districts, 7% in the largest); median 12 months to first delivery; about USD 462,000 of federal money per additional bus in service. Descriptive. |
| Spread to neighbours | Same (R58, R58b) | Identification held (balance p 0.32–0.47); precision insufficient (bound = half the direct effect). Closed for one round. |
| Attendance, test scores | Same (R55) | Cannot be decided yet: detectable ±0.02 SD against a benchmark of 0.008–0.015. |
| Effectiveness (rivers) | France, works dates (R57) | Gate failed: rivers already worsening before new plants (+0.04 to +0.09); a 2024 ministry paper reports −26% in one basin. |
| | Poland (R60, R60b) | Within-plant design has 19–33 plants; matched across-plant design keeps 76.8% of plants (bar 80%). Closed. |
| | France, 2006 zone orders (R62, R62b) | Closed in review: no within-basin comparison; unstable deadline fields; 54 and 68 clean stations in the bound groups. |
| | EU-wide | Not tested: the agency's river tables were unreachable all day. Plant rounds 2012–2022 are in hand (coastal regions). |
| Cost | Wastewater | Not reached. |
* Substantive finding across both countries: treatment works follow river deterioration, so works dates are not a
  clean source of timing.
* Position: the bus result stands on its own as a short randomised paper. The river-quality link is not
  established in France or Poland. The unified Article is not supported by the evidence as of this date; the
  plan's stop rule waits only on the untested EU-wide version.
* Data supplied by the author and now on disk: Polish river results 2016–2025 and station programmes, nine French
  portal exports 2016–2024, EU plant and discharge-point archives.

### R63 and desk review of the zero-emission fleet configuration (2026-12-05)
* R63: the fleet cases on one measure (`results/revival/r63_common_measure.json`,
  `figures/fig_headroom_delivery.png`). All stored numbers re-ran exactly except the federal baseline: the memo's
  "0.3% in FY21" was hard-coded and does not reproduce; from the stored panel the zero-emission share of
  acquisitions excluding the Postal Service is 0.8, 0.8, 0.7, 3.3, 14.4, 13.1, 2.4% for FY2019–25.
* Prior-work search for the bus lottery: nothing found that uses the 2022–2024 lotteries as random assignment
  (`research_notes/School bus lottery prior work/notes.md`); several indexes were blocked. The lottery was drawn
  within funding pool as well as state and priority; R54b does not yet condition on pool.
* **Fresh desk review of the composite (package: lottery, ferries, federal series, slack cases, audit as context):
  decline at desk. Article about 5%, Analysis about 10%.** My own prior estimate (15–25% as an Article) was too
  high.
  * Its reading: the one strong result shows that paying for buses yields buses; it is a take-up rate, not a test
    of requirements. The cases do not share units, a rebate has no "required share", and only two points in the
    figure are interpretable. Not one argument.
  * Its advice: two narrower papers. (1) The lottery alone, deepened: condition on funding pool; verify buses in
    both arms from administrative records; add diesel displaced, tonnes and cost per tonne; replicate on the 2023
    round; develop the small-district non-completion gradient. It puts that at about 20–25% as an Article after
    two to four months. (2) The audit as a standalone Analysis after human validation, about 25%.
  * Defects it found, accepted: 84.0 − 8.0 = 76.0 but the table says 76.2 (the latter is the state-adjusted
    difference; unexplained in the package); the federal "100% required" was a 2027 target and the series covers
    all acquisitions, not light-duty only; announcements-based outcome data probably record federally funded buses
    better, which inflates the effect and helps produce the no-crowding-out null; internal jargon on the figure.
* Four configurations have now been reviewed (audit alone; audit plus older results; this composite): every
  composite scored below its parts. Composites are closed as a route.

### R64–R66: the school-bus lottery as a stand-alone paper (2026-12-05). SUPERSEDED for all numbers by R69 (369 selected, 889 non-selected; see the next section and `results/revival/r69_main_table.md`)
Full record: `results/revival/R64_LOTTERY_PAPER_PLAN.md`; working summary: `LOTTERY_PAPER_SUMMARY.md`; figures:
`figures/fig_lottery_by_quarter.png`, `figures/fig_lottery_benefit_by_county.png`.
* **Result (re-created independently at every step).** One priority rule for both arms (368 selected, 889
  non-selected): +76.0 points (SE 3.4) in districts with an electric bus recorded as delivered, +4.76 buses
  (SE 0.51); within application type +77.0 (3.4); counting buses awarded or ordered +63.1 (3.4). At the draw 3.0%
  against 2.6%. Buses requested balanced (p = 0.32); joint covariate test p = 0.09.
* **Without the award:** non-selected districts rose from 2.6% to 8.0% delivered in three years; 48 of the 73 with a
  bus have one with no federal source on record; a further 15% hold a later federal award not recorded as delivered.
* **Take-up:** 13% of electric awards produced no bus; 16.8% of the smallest third of winners against 6.2% of the
  largest.
* **Cost:** award per additional bus USD 462,000 (382,000–586,000); USD 419,000 excluding awards with no bus.
* **Modelled:** 7.0 t CO2 per bus-year (3.9–15.2); published health-plus-climate benefit per additional bus USD
  51,000–116,000 against a published extra cost of 156,000; 53% (44–61) of additional buses in small-metro,
  micropolitan and rural counties.
* **Threats sized:** stage lag (effect 63 points if every ordered bus were delivered); omitted state-funded buses
  (New York only); about 63 applications on neither list (64 points if all were bus-less winners). Not a floor.
* **Desk review (fresh reviewer, before repairs):** Article 10%, Analysis 30%, Brief Communication 20%. Eleven
  errors or overstatements accepted and repaired (R66). Framing adopted from it: full subsidy, near-total
  additionality, incomplete take-up. Not followed: dropping the benefit calculation entirely; it is kept as a
  labelled second-order result.
* **Open, needs the author:** the Excel export of the agency's award table (2023 round, dollars paid, withdrawals,
  close-out). **Closed for now:** a measured downstream outcome (R55); vintage of scrapped buses (coverage 44%).

### R68–R70: award records, one table, allocation rule; three desk reviews (2026-12-05)
Record: `results/revival/R68_AWARD_RECORDS_PLAN.md`, `r69_main_table.md`, `R70_ALLOCATION_RULE_PLAN.md`; summary
`LOTTERY_PAPER_SUMMARY.md` (regenerated from R69 and checked line by line, about 150 items).
* **Author-supplied files:** the agency's award table (782 rows, both rounds) and federal spending records.
* **R68.** All 341 name-matched district IDs agree with the official IDs. 44 of 391 selectees are no longer in the
  table. On the agency's completion records the effect is 74.3 points (SE 3.1) against 75.9 (3.3) in the adoption
  data; 71.6–72.6 if rebates not yet closed out are counted; 63.0 at any stage under any programme. The adoption
  data lag for later rounds (37 closed out, 6 recorded). The 2023 lottery cannot be analysed as drawn.
* **R69, main sample 369 / 889.** Award per additional bus USD 425,000 (351,000–538,000). 37% of 2022 projects sit
  exactly at USD 395,000 per bus and 60% of 2023 priority projects at USD 345,000, the programme maxima.
* **R70 (modelled; proposed by a reviewer; re-created independently).** The as-run allocation is consistent with a
  random draw among priority applicants. Filling priority applicants' requests from the largest cities downward
  would carry 1.60 times the published health benefit of the same buses (1.60–1.79 across variants; 1.29 with
  climate added), serving about 259 priority districts instead of 358, none in the most rural counties. Dropping
  the priority rule gains 12%. In levels, even the ranked rule gives about USD 101,500 per bus against an extra
  cost of 156,000.
* **Desk reviews (three fresh reviewers):** Article 10% / 5% / 5%; Analysis 30% / 15% / 20%; Brief Communication
  20% / 25% / 20%. All three: a randomised result on a delivery count with no measured consequence is not an
  Article at this journal. The third names Environmental Research Letters, Transportation Research Part D and
  Energy Policy as better-than-even homes for the package as it stands.
* **Not run:** R71 (county-level values from the valuation's public code) was refused by the session's permission
  check and waits on the author.

### R72–R77: attendance power, then an open search beyond procurement (2026-12-05 to 2026-12-06)
* **R72.** The lottery could detect an effect on chronic absenteeism of about 0.9 points; the only prior evidence
  implies 0.2–0.4. (Corrected 2026-12-06: 0.9 falls in the plan's middle branch, "report the largest effect the
  design could rule out", not in "not decidable"; and the statement that the last route from the lottery to an
  Article was closed was wrong: the 2023 round's selection can be rebuilt from public state releases.)
* **Open search (author's instruction: stop confining the search to procurement).** Five independent searches, none
  told about earlier work; 53 candidates merged to 44 (`reports/Open sustainability Article directions.md`).
  The journal's 2024–2026 record: 60 papers verified as public-data-only, 32 of them Articles, nearly all either a
  new global measurement with a headline number and a deposited dataset, or a natural experiment with a measured
  outcome; footprint accounting landed as Analysis five times in seven.
* **Selection (R73, rule fixed before any search).** Seven candidates taken through prior work and, where they
  survived, a data gate with the plan reviewed first. None came through:
  flaring, floodplain building and ships under the EU carbon price fell to prior work (the last two to deposits of
  October and November 2026 using the same data and design); sulphur limits went to reserve (worldwide claim
  filled); fuel-price reforms failed twice on price data alone (21 events against 25; pass-through not a stable
  trait); the targets ledger failed on open sources (367 scoreable against 400, all but one renewables); the
  trade-bans ledger failed on what a plain request can fetch (16 against 300).
* **What it cost.** Searches, plan reviews and small downloads. No satellite data, no trade data and no outcome
  estimate were touched.
* **Lessons recorded in `FAILURES.md`.** Measurements needing one or two open downloads are made by others within
  months; test an exposure on its own data for reliability before any outcome; count scoreable units from
  metadata before reading; a page that opens is not a dataset that downloads.
* **Open, needing the author:** two WTO registers exported in a browser (trade bans); an account for the full
  climate-policy document corpus (targets); the earlier R71 run of third-party code (county health values).

### R78–R80 and the independent reviews (2026-12-06). CURRENT STATE
* **R78.** The author exported the two WTO registers. The quantitative-restrictions register holds 345
  environmental prohibitions from 62 members, but only 35 carry a real start date in 2010–2020 (16 actors),
  against a bar of 300 and 60. The cross-country ledger of dated environmental trade bans is closed.
* **R79/R80.** A pilot on 30 randomly drawn laws from the reference database of climate laws (two model coders):
  retrieval and agreement bars met, codability and the language gap not. The revised design was stopped at review
  before any main-sample law was opened: whether anyone is bound to a number is a property of statute plus
  delegated regulation, not of one database entry; the pilot's quantified cases were two blending shares and two
  tax rates. The independent assessment adds that this line should not have been started: it reused my own idea
  after an open search.
* **Independent assessment, main points (accepted unless noted):**
  * no Article at this journal exists in the results as they stand, and nothing for Nature;
  * **the 2023 lottery round was closed wrongly.** The agency published a release per state in May 2024 naming
    every selected district with dollars and buses, as my own input notes record; the as-drawn selection can be
    rebuilt. The round also has a partial-subsidy tier (USD 200,000 a bus against 345,000) and no later rebate
    round for its losers;
  * the sulphur-limits lead was shelved on one abstract and never gated; 366 renewable targets and their outcome
    series are on disk unscored; the fuel-event design was closed on an unanchored count;
  * missed in data on disk: district transport spending as a measured consequence of the lottery; the audit's
    product-group contrast (construction 2.69 Gt with almost none under any numeric rule, equipment 0.70 Gt with
    0.48 Gt) as its headline; an unopened data model inside the ferry workbook that may hold energy by route;
    law-firm disagreement across all policy areas (1,164 surveys on disk, about 185 analysed);
  * agreement between language-model coders is not validation, and simulated desk-review percentages are not data.
* **Its odds (one reviewer's judgement):** lottery as it stands, Article 5–8%, Analysis about 20%, Nature
  Communications 15–20%, a field journal 70–80%; with a 2023 round that replicates and a partial-subsidy contrast,
  Article 12–18%, Analysis 30–35%, Nature Communications about 30%.
* **Next, in its order:** rebuild the 2023 as-drawn selection list (plan first); a power check on district
  transport spending; then the paper.

### R81–R82: the 2023 lottery round, rebuilt and estimated (2026-12-06)
* The 2023 selection as drawn was rebuilt from 49 live state news releases (533 announced against "approximately
  530"; 514 matched after a pre-specified extension of the name rules). Two of my count bars (150 announced in the
  priority tier; 95% of table districts found in a release) missed by small margins and are recorded as failed;
  they were unanchored and the plan had not been reviewed. A new design (R82) set its bar on precision and was
  reviewed before any outcome.
* The review removed the partial-subsidy comparison (the standard-rate waitlist is 68 districts, half in New York)
  and fixed the group rule on the agency's pre-draw priority list.
* **Result, priority group, intention to treat (109 selected, 145 waitlisted, 32 states; balanced, p = 0.48):**
  adoption data or agency close-out 36.7% against 5.5%, **+31.0 points (SE 5.1)**; adoption data alone +4.0 (3.7);
  agency table only +30.4 (4.6). Re-created independently with own code; identical.
* 23% of selected priority districts and 41% of standard-rate districts are no longer in the agency's table,
  against 11% in 2022.
* The lottery paper now has two rounds: money is additional in both; delivery under the same programme was far
  weaker a year later. Still no measured consequence.
