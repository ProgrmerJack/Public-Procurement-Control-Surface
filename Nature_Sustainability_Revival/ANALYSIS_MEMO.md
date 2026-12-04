# Reviving the paper for *Nature Sustainability*: analysis memo (v3)

**Date:** 2026-12-04 · **Branch:** `claude/nature-sustainability-paper-fipsaq` (committed locally; not pushed)
**Code:** `scripts/revival/r1–r15*.py` · **Results:** `results/revival/*.json` · **Figures:** `results/revival/figures/fig1–fig5`
**Pre-registrations:** `results/revival/R2_ANALYSIS_PLAN.md` (eForms 2024–25) and `results/revival/R12_REPLICATION_PLAN_2026.md`
(held-out 2026 data). Each was committed *before* the data it governs were fetched.
**Legal sources:** `LEGAL_DATES.md`, `MANDATES_RESEARCH.md`.

## 0. Bottom line (v3, after the editor-roadmap round)

The surviving paper has **three robust, pre-registered or replicated results** and **two honest nulls on environmental
outcomes**.

**Robust results**

1. **Europe's procurement markets are thinning.**
   * Single bidding rose ~1 pp a year within markets (2016→2022) and has stayed at **34–35% through 2026**. It rose in
     93% of EU/EEA countries and in every carbon tier.
   * The rise is **much weaker outside the EU:**
     * −0.4 pp a year across 14 non-EU OCDS systems (difference +1.6 pp a year, p = 0.0001);
     * +0.24 to +0.58 pp a year within office × product in **US federal procurement** (FPDS, FY2012–25), about half the
       EU rate.
   * It is driven by the **supply side**:
     * tender design explains **0%** of the trend, and the trend persists within buyer;
     * the entrant share of awards falls 1.2 pp a year;
     * winners per award are falling.
   * **About a quarter of procurement-embodied emissions** (23–27%, roughly 51 MtCO₂e a year in TED-visible contracts)
     are now bought from a sole bidder.
2. **Thin markets are expensive.** Single-bid awards cost **+13% (TED 2012–23), +16% (eForms 2024–25) and +17% (2026,
   pre-registered)** relative to the buyer's estimate. That is ~**€9–15 bn a year** in TED-visible contracts.
3. **Green criteria are not the problem.**
   * Voluntary green award criteria show **no competition cost** in three independent EU samples (2.1 M legacy awards;
     0.4 M eForms awards under a locked plan; **0.23 M held-out 2026 awards, pre-registered and confirmed**) **and in US
     federal procurement**. US sustainability clauses change the single-offer probability by −0.5 pp (SE 1.2) within
     office × product × year (N = 137 k), and add 0–3% post-award cost growth.
   * Their price premium is **0–1%**.
   * Universal green **mandates** have at most a modest competition cost. Pooling Italy CAM, the Clean Vehicles
     Directive and Lithuania gives **+2.5 pp (95% CI −0.2 to +5.1)**. Lithuania has the strongest first stage and shows
     +2 to +7 pp.
   * Thin markets cost **~11× (conservative ≥3×)** what applying green criteria to the same contracts would cost, and
     **~3×** the EU ETS carbon value of the emissions embodied in them.

**Honest nulls and failures**

* **Delivered environmental outcomes:** in 4,240 Clean Vehicles Directive award notices (2024–26), competition does
  **not** change the delivered zero-emission or clean vehicle share. The environmental content is set by the buyer's
  specification; competition sets the price.
* **"Green criteria select greener suppliers only when contested"** was exploratory in 2024–25 (+0.33 pp). It was
  **not confirmed** in the pre-registered 2026 replication: contested +0.12 pp, one-sided p = 0.23.
* Winners matched to EU ETS emissions show directionally consistent but non-significant differences
  (3,444 awards, 511 firms).

**The resulting thesis:**

> Green public procurement in Europe is limited not by the cost or competition burden of green criteria, which is
> negligible, but by a decade-long, Europe-specific thinning of supplier markets that raises prices by ~15% on a
> quarter of procurement-embodied emissions. Green criteria and mandates do not cause it, and transparency reform did
> not fix it.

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

**Strongest title:** "Thinning supplier markets, not green criteria, limit Europe's climate procurement".

**Strengths an editor will see:**
* breadth: ~12 M EU awards, six sources, 14 non-EU systems, and the US federal universe;
* two pre-registrations, with the confirmatory replication on held-out 2026 data;
* a counter-intuitive, policy-timed message ahead of the directive revision, NZIA and Clean Industrial Deal procurement
  rules: green criteria are not what makes procurement uncompetitive or expensive;
* candour about the nulls.

**Remaining weakness for *Nature Sustainability*:** there is still **no delivered environmental outcome that responds to
competition**. The two attempts (clean-vehicle shares; greener winners) are null. The carbon dimension is the *stakes*
(51 Mt a year bought uncontested), not an estimated effect. The independent editor review said this is decisive for
this journal.

**Realistic venues:**
* *Nature Communications* or *Nature Climate Change* (policy analysis) if the climate-policy angle is framed tightly;
* *Economic Policy*, *Climate Policy* or JEEM for the economics.
* A *Nature Sustainability* "Analysis" remains possible but is not a desk-safe bet.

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
