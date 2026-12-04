# Reviving the paper for *Nature Sustainability*: analysis memo (v2)

**Date:** 2026-12-04 · **Branch:** `claude/nature-sustainability-paper-fipsaq` (committed locally; not pushed)
**Code:** `scripts/revival/r1–r9*.py` · **Results:** `results/revival/*.json` · **Figures:** `results/revival/figures/fig1–fig5`
**Locked plan (R2):** `results/revival/R2_ANALYSIS_PLAN.md` · **Legal treatment dates (R7):** `LEGAL_DATES.md`

## 0. Bottom line

The original paper ("Governance Reform Unlocks Decarbonization Dead Zones") is dead: its causal claims fail on clean
data (§5). In its place there is a broader and more consequential paper with **five datasets, roughly 12 million awards,
and two quasi-experiments**:

> **Europe is losing competition in public procurement, and that is what limits green procurement, not the cost of going green.**
>
> 1. Since 2016, single bidding in EU public contracts has risen by ~1 pp per year *within* markets, in every carbon
>    tier and in 28 of 30 countries. No such rise appears in 14 procurement systems outside the EU (difference
>    +1.6 pp/yr, p = 0.0001). Today **~27% of procurement-embodied emissions are bought from a sole bidder**, up from ~18%.
> 2. **Losing competition is expensive:** a single bid raises the price by **13–16%** relative to the buyer's own estimate,
>    in two independent datasets. That is about **€13–19 bn a year** across TED-visible contracts.
> 3. **Going green is cheap and does not deter bidders.** Voluntary green award criteria change prices by **0–1%** and
>    leave single bidding unchanged or lower, in 2.1 M legacy awards and 0.4 M eForms awards (locked pre-analysis plan).
>    Two **green mandates** (Italy's compulsory CAM criteria; the EU Clean Vehicles Directive) show no detectable
>    competition cost. The pooled effect is +3.0 pp, 95% CI −1.3 to +7.2.
> 4. **Green criteria select greener suppliers only where there is competition.** Within buyer, green criteria raise the
>    probability that an SBTi-validated firm wins in contested tenders, with no effect in single-bid tenders
>    (exploratory). Competition alone, without criteria, does not select greener firms (pre-registered null).
>
> **Implication:** competition and green criteria are complements. Market-opening pays for itself many times over and
> should be the first pillar of the EU's 2026 procurement-directive revision and of NZIA/CID low-carbon procurement.

## 1. Data (all new relative to the old paper except the Zenodo deposit)

| Source | Coverage | N | Used for |
|---|---|---|---|
| Zenodo 10.5281/zenodo.21176249 (clean raw-TED rebuild) | EU/EEA 2012–23 | 8.18 M TED awards | R1 erosion, Directive DiD |
| **Official TED CSV** (data.europa.eu `ted-csv`), 8-digit CPV, buyer IDs, award-criteria text, estimate vs award value | EU 2012–23 | 9.6 M awards | R1 replication, R5 green criteria and prices, R7 mandates |
| **TED Search API v3, eForms** (BT-06/774/805 green flags, BT-759 tenders, BT-710 lowest tender, winner names) | EU 2024–25 | 675 k notices | R2, R6, R7 (CVD), R8 |
| **Open Contracting registry** (OCDS bulk, 19 publishers screened) | 14 non-EU series, 2005–25 | ~4.7 M tenders with bid counts | R9 global contrast |
| SBTi target registry; EXIOBASE 3.8.2 CPV weights | — | 14 k firms; 40 sectors | R8; carbon weighting |
| National legislation (Gazzetta Ufficiale, EUR-Lex NIM, 25 national legal databases) | — | — | R7 treatment dates |

## 2. Results

### R1 — A decade of eroding competition, in every carbon tier (Fig. 1)
`r1_competition_erosion.py`; replicated on the independent TED CSV in `r10_replication_mechanism_cost.py`.

* Single-bid share: **26.4% (2012) → 34.2% (2023)**. Notice level: 24.8% → 36.8%. Excluding PL: 16.6% → 28.5%.
  eForms 2024–25: 33.9% and 33.7%.
* Within-market trend over 2012–23: about +0.8–1.1 pp/yr for each carbon tercile. On the independent CSV source: **+1.04 pp/yr**
  (SE 0.12). The rate is flat in 2012–16 and rises from 2017.
* Shift-share decomposition: the rise is entirely within markets (+9.6 pp); changes in sector mix offset it (−2.8 pp).
  82% of country×sector markets rise in each carbon tier, as do 28 of 30 countries.
* The rise survives a worst-case bound for undisclosed bid counts: 21.5% → 26.0%.
* **Uncontested carbon:** sole-bid awards' share of procurement-embodied emissions (EXIOBASE) went from **17.6% to 27.4%**.
  In high-carbon sectors it went from 14.1% to 22.6%.
* **Mechanism (descriptive; `r10_replication_mechanism_cost.py`):**
  * distinct winners per 100 awards fall by **0.84 per year within markets** (p = 0.004), so supplier pools are thinning;
  * cross-border bids fall from 0.25 to 0.16 per award in raw averages (2017–23), but not significantly within markets
    (p = 0.31);
  * SME and non-SME bid counts show no significant within-market trend.
* Directive 2014/24 (staggered DiD, clean panel): **+3.5 pp** [−0.4, +7.4], permutation p = 0.16. The flagship
  transparency reform did not reverse the trend.

### R9 — The erosion is European, not global (Fig. 5)
`r9_global_contrast.py`; data in `results/revival/global/` (publisher-by-publisher caveats in `global/README.md`).

* EU/EEA: **+1.16 pp/yr** (SE 0.20); 93% of 29 countries rising.
* 14 non-EU series (Dominican Rep., Paraguay, Ecuador, Peru ≤2013, Guatemala, Chile ×2, Québec, Georgia, Kosovo,
  Rwanda, UK FTS, Nigeria, Panama): **−0.40 pp/yr** (SE 0.33); 43% rising.
* **Difference: +1.57 pp/yr (p = 0.0001); +1.56 (p = 0.002) in the common 2012–23 window.**
* Caveats:
  * definitions differ across systems (tender vs lot; `numberOfTenderers` vs bids list), so only within-series trends
    are compared;
  * Peru has a 2014 system break and is truncated at 2013;
  * the UK window is short;
  * Québec's coverage expands over time.

### R5/R6 — The price of losing competition vs the price of going green (Fig. 3)
`r5_green_criteria_legacy.py`, `r6_eforms_prices.py`

* **Single bid:** +12.3 log points (**+13.1%**) relative to the buyer's estimate, within buyer, on 1.30 M TED awards
  2012–23. Within buyer × 4-digit CPV it is +12.6%. In eForms 2024–25 it is **+16.1%** (N = 24,877).
* **Prices fall monotonically with the number of bids:** at 10+ bids they are −23% (TED) and −32% (eForms) relative to
  a single bid.
* **Green award criteria:** **+1.1%** within buyer (p = 0.045); +0.6% (n.s.) within buyer × market; **+0.1%** (n.s.)
  in eForms.
* **Scale:**
  * single-bid awards are worth €110–160 bn a year in TED-visible value (2019–23);
  * the excess cost is about **€13–19 bn a year** (central estimate, average multi-bid counterfactual) or €8–12 bn a year
    (conservative, two-bid counterfactual);
  * €40–64 bn a year of single-bid value lies in high-carbon sectors.
  * Value totals are noisy (notified values, outliers), so these are order-of-magnitude figures.

### R2/R5 — Voluntary green criteria do not thin competition (Fig. 2)
* **eForms 2024–25 (locked plan):** green-flagged tenders are **2.2 pp less** likely to receive a single bid within buyer
  (95% CI −3.3 to −1.0; N = 371 k; 56 k buyers). The gap is −4.1 pp in high-carbon sectors. The result is robust to
  leave-one-country-out, country weights, multi-lot notices, EEA-only and open procedures, and to a placebo
  (p < 0.005).
* **TED 2012–23** (green criteria text-mined in 24 languages; 2.1 M awards, 149 k buyers):
  * −0.7 pp within buyer (p = 0.009);
  * **0.0 pp within buyer × CPV-4 market**, with SE 0.4, which rules out increases above +0.8 pp;
  * bidder counts +2.5%.
* **Adoption event study** (5,472 buyer×market units adopting green criteria; stacked design):
  * no rise in single bidding after adoption (pooled −2.3 pp), but pre-period coefficients are also negative, so a
    decrease is not claimed;
  * bidder counts +7.5% (p = 0.017).
* **Price-only award** (the non-green comparator) is associated with **+4.1 pp** single bidding.

### R7 — Do green mandates thin competition? Two quasi-experiments
`r7_green_mandates.py`; dates in `LEGAL_DATES.md`

* **Italy CAM:** mandatory from Feb 2016 (50% or 100% depending on category) and 100% for all categories from May 2017;
  CPV coverage taken from the sourced decree list. The triple difference IT × CAM-CPV × post, against the same CPVs in
  26 other countries, gives **+1.8 pp** (SE 2.1). Code-permutation p = 0.61; country-placebo rank 5 of 27; flat
  pre-trends.
* **Clean Vehicles Directive 2019/1161:** covered vehicles and services, 2017–25, legacy + eForms, 25 countries with
  sourced application dates.
  * Staggered DiD: **+3.5 pp** (p = 0.19).
  * Stacked clean-control design: **0.0 pp**.
  * Against vehicles and machinery the Directive does not cover: +2.1 pp (p = 0.22).
  * The first stage (green criteria in covered tenders) is weak: +3 pp (p = 0.14).
  * Descriptively, single bidding in covered clean-vehicle markets rose from ~35% to ~50% (2021 → 2024–25); the
    timing does not identify the Directive as the cause.
* **Pooled mandate effect: +3.0 pp (95% CI −1.3 to +7.2).** There is no detectable competition cost, and effects above
  ~7 pp are ruled out.
* Germany's AVV Klima (federal buyers, 2022) has no measurable first stage in award criteria, so it is not used.

### R8 — Green criteria select greener suppliers only where there is competition (Fig. 4; EXPLORATORY)
`r8_green_criteria_select_greener.py`: winner names (eForms) matched to the SBTi registry; base rate 1.5%.

* Green criteria → SBTi winner, **within buyer, contested tenders: +0.33 pp (+21% relative; p = 0.042)**.
  Leave-one-country-out: +0.26 to +0.38.
* **Single-bid tenders: −0.02 pp (n.s.).** Interaction −0.30 pp (p = 0.028; placebo-permutation p = 0.005).
* Caveats:
  * raw contested shares show no green gap (1.59% vs 1.61%); the effect appears only within buyer × market;
  * name matching is noisy;
  * the absolute effect is small;
  * not pre-registered.
* Complements the **pre-registered within-tender null** (R3, `results/eforms_competition/BATTERY_VERDICT.json`):
  among bidders, competition *without* green criteria does not select greener firms (OR 1.02).

## 3. Proposed article

**Title (≤10 words):** "Shrinking competition, not green criteria, limits Europe's climate procurement".
Alternative: "Europe's green public procurement needs competitive markets".

**Display items:**
* Fig. 1: erosion by carbon tier, within-market trends, uncontested carbon.
* Fig. 2: green criteria and competition.
* Fig. 3: price of competition vs green.
* Fig. 4: green criteria need competition.
* Fig. 5: Europe vs world.
* Table 1: mandate quasi-experiments.

**Abstract sketch (~150 words):** Public procurement is the EU's largest lever for low-carbon demand. Using 12 million
contract awards from five sources, we show that competition for European public contracts has eroded for a decade, a
trend absent in 14 procurement systems elsewhere. The share of procurement-embodied emissions bought from a sole bidder
rose from 18% to 27%. Single-bid awards cost 13–16% more, roughly €13–19 billion a year. In contrast, green award
criteria raise prices by at most 1% and do not deter bidders; neither do two green-procurement mandates. Green criteria
shift awards toward firms with science-based targets only where tenders are contested. Competition and green criteria
are complements: restoring contestability is a self-financing precondition for climate-effective procurement.

## 4. What reviewers will attack, and status

| Concern | Status |
|---|---|
| Is the erosion an artefact of data and schema changes? | Shown on two independent TED builds; within-market; not lot-splitting; bounds; continues into eForms. Notice/lot unit differences are flagged. |
| Price effect is endogenous: bidder count is correlated with unobserved tender attractiveness | Within buyer × 4-digit market FE. Interpret as the price gap of thin markets, not a causal bidder effect. The literature (e.g. Coviello & Mariniello, Fazekas) finds similar magnitudes. Converting to € requires a counterfactual assumption, so a range is given. |
| Voluntary green criteria are endogenous | Three designs agree: within buyer × market FE, adoption event study, mandates. Mandates are the causal anchor but imprecise (±4 pp SE): **state the CI honestly.** |
| Carbon weights are sector-level | Used only as the "stakes" weight; ρ = 0.82 vs Eurostat. Add a second-MRIO sensitivity before submission. |
| R8 is exploratory | Label it as exploratory; consider pre-registering a replication on 2026 eForms data. |
| Global comparison is not like-for-like | Within-series trends only; publisher caveats documented; the conclusion is robust to dropping Peru, the UK and short series. |
| Overlap with the *Scientific Data* descriptor | Disclose. All of R2 and R5–R9 is new; R1 uses the deposited data. |

**Still worth doing before submission:**
1. Freeze the eForms API pull, the OCDS aggregates and the TED CSV-derived files in a new Zenodo version.
2. Add a second MRIO for carbon weights.
3. Add Single Market Scoreboard benchmarks per country.
4. Do a manual audit of ~200 green-criteria text matches for precision and recall.
5. Run an EUTL/E-PRTR winner match as a second "greener supplier" signal (the EUTL zip is not in this container).

## 5. Verdict on the original manuscript's claims (unchanged)

* Directive −7.2 pp: now +3.5 pp on clean data.
* RDD: dead.
* E-PRTR +65%: a facility-size artefact.
* Governance-contingent carbon premium: refuted.
* N = 21.6 M: inflated by the 2018 vintage.
* Within-tender green selection: pre-registered null.

None of these are used.

## 6. Reproduction

```bash
pip install duckdb pyarrow pandas statsmodels pyfixest matplotlib
export DEPOSIT=… EFORMS_DIR=… TEDCSV_DIR=…
python scripts/revival/r1_competition_erosion.py
python scripts/revival/r2_fetch_eforms_api.py && python scripts/revival/r2_parse_eforms.py && python scripts/revival/r2_green_vs_competition.py
bash scripts/revival/r4_download_ted_csv.sh && python scripts/revival/r4_build_ted_csv.py
python scripts/revival/r5_green_criteria_legacy.py && python scripts/revival/r6_eforms_prices.py
python scripts/revival/r7_green_mandates.py && python scripts/revival/r8_green_criteria_select_greener.py
python scripts/revival/ocds/*.py   # see results/revival/global/README.md (OCDS aggregates are committed)
python scripts/revival/r9_global_contrast.py && python scripts/revival/r10_replication_mechanism_cost.py && python scripts/revival/r3_figures.py
```
