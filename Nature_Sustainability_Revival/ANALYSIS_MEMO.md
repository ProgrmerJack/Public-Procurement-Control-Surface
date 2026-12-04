# Reviving the paper for *Nature Sustainability* — analysis memo

**Date:** 2026-12-04 · **Branch:** `claude/nature-sustainability-paper-fipsaq`
**Data:** Zenodo 10.5281/zenodo.21176249 (clean raw-TED rebuild, 8.18M TED awards) + a new pull of all
2024–2025 eForms award notices from the TED Search API (674,946 notices).
**Code:** `scripts/revival/` · **Results:** `results/revival/` · **Locked plan for the new test:**
`results/revival/R2_ANALYSIS_PLAN.md` (committed before the full-sample run).

---

## 1. Verdict on the original manuscript

The original *Nature Sustainability* submission ("Governance Reform Unlocks Decarbonization Dead Zones")
**cannot be revived as written**. The repository's own audits, plus my re-runs on the clean deposit, show:

| Original claim | Status | Evidence |
|---|---|---|
| Directive 2014/24 cut single-bidding by −7.2 pp (C&S) | **Dead.** Wrong sign on clean data | Re-run here: ATT **+3.5 pp**, bootstrap 95% CI [−0.4, +7.4], permutation p = 0.16 (only 3 group-time cells). Earlier −17 pp was an artifact of the corrupted 2018 vintage (`results/causal_id/fix1_artifact_diagnosis.json`). |
| EU threshold RDD (+0.32 bidders) | Dead | Real and placebo cut-offs all "significant", inconsistent signs (`results/audit/PUBLICATION_PLAN_NEW_ANALYSES.md`). |
| E-PRTR: single-bid contracts +65% CO₂ | Dead | Facility-size composition; −0.1% within emission deciles. |
| Governance-contingent carbon premium | Refuted | Pre-registered sign test: ρ(premium, rule of law) = +0.33, wrong direction. |
| N = 21.6M contracts | Wrong | 2018 vintage inflated 24×; clean file has 8.18M TED awards. |
| Within-tender: competition selects greener winners | Null (pre-registered) | OR 1.02 [0.94–1.12]; high-carbon signal failed reweighting/placebo. |

Resubmitting anything close to the old story would not survive review, and given the earlier desk
review the editors would likely recognise it.

## 2. What the clean data actually show (and why it is a better paper)

The robust findings point to a **different, more policy-relevant paper**: competition in EU public
procurement has been **eroding for a decade, including in carbon-intensive markets**. In the new
eForms data, **green award criteria do not drive this erosion; they come with *more* bidders.**
That speaks directly to live EU policy: the Net-Zero Industry Act's mandatory sustainability criteria,
the Clean Industrial Deal's low-carbon procurement push, and the 2026 revision of the procurement
directives. All of these face the objection that green criteria will scare off bidders.

### R1 — A decade of eroding competition, in every carbon tier (TED 2012–2023, clean rebuild)
`scripts/revival/r1_competition_erosion.py` → `results/revival/r1_competition_erosion.json`, Fig. 1

* Single-bid share of EU/EEA above-threshold awards: **26.4% (2012) → 34.2% (2023)**. At notice level:
  24.8% → 36.8%. Excluding Poland: 16.6% → 28.5%.
* Flat over 2012–16, then rising about 0.6–0.8 pp per year **within country×sector markets** over
  2017–23 in every carbon tercile. High-carbon sectors were the most contested but rose fastest in
  relative terms: **15.3% → 25.8%** (country-equal weights).
* Shift-share for 2012–14 vs 2021–23: the rise is **entirely within markets** (+9.6 pp). Shifts in
  sector mix *offset* it (−2.8 pp). In each carbon tercile, **82% of country×sector markets** got
  worse, and **28 of 30 countries** did.
* The rise holds under the extreme assumption that every undisclosed bid count was multi-bid
  (lower bound 21.5% → 26.0%). It continues into the eForms era: 33.9% (2024) and 33.7% (2025) at
  award level.
* **Uncontested carbon:** single-bid awards' share of procurement-embodied emissions (EXIOBASE
  weights; value capped at €10m; frameworks excluded) rose from **17.6% to 27.4%**. In high-carbon
  sectors it rose from 14.1% to 22.6%.
* The flagship transparency reform did not reverse the trend (DiD above).

### R2 — Green criteria are not the cause; they come with more bidders (eForms 2024–25, NEW)
`scripts/revival/r2_*.py` → `results/revival/r2_green_vs_competition.json`, Fig. 2. The specification
was locked before the full-sample run; a first look at 5 months is disclosed in the plan.

* Sample: 401,165 single-lot awards, 56,238 buyers. 13.1% carry a green flag (BT-06 env-imp,
  BT-774 or BT-805).
* **Primary (locked):** within buyer, with country×CPV×procedure, month and value-decile fixed
  effects, green-flagged tenders are **2.2 pp *less* likely to get a single bid**
  (95% CI −3.3 to −1.0, p = 0.0003, N = 371,173). Tender counts are about 5% higher (log-tenders
  +0.050, p = 0.0002).
* **The effect is stronger in high-carbon sectors:** green × high-carbon interaction −2.8 pp
  (p = 0.003), so about −4.1 pp in total.
* Robustness checks all pass:
  * leave-one-country-out for the 6 largest countries: −1.3 to −2.8 pp, all p < 0.04
  * country-equal weights: −2.0 pp
  * multi-lot notices included: −1.9 pp
  * EEA-only and open procedures only: unchanged
  * within-cell permutation placebo: null SD 0.26 pp, p < 0.005
* **Comparator:** price-only award goes with **+4.1 pp** single-bidding (p < 10⁻¹⁰). Thin
  competition tracks crude, price-only tendering, not green criteria.
* Component flags all point negative. They are significant for the BT-06 environmental objective
  and borderline for climate mitigation (p = 0.08) and formal EU/national GPP criteria (p = 0.28,
  small n).

### R3 — Competition alone does not pick greener firms (pre-registered, existing)
`results/eforms_competition/BATTERY_VERDICT.json`: within contested tenders, greener bidders
(SBTi/EUTL/E-PRTR) are no more likely to win (OR 1.02). **So contestability is necessary but not
sufficient:** green outcomes need explicit criteria, and those criteria need bidders.

### Proposed narrative
> **Title (≤10 words):** "Green public procurement meets Europe's thinning supplier markets"
> (alternatives: "Shrinking competition, not green criteria, limits climate procurement in Europe").
>
> **Core claim:** Over 2012–2023 the share of EU public contracts awarded on a single bid rose by
> about a third, within markets and across all carbon tiers. More than a quarter of procurement-embodied
> emissions are now bought without competition. Green award criteria do not cause this: in 400,000
> eForms awards they coincide with more bidders, most of all in carbon-intensive sectors. And
> competition alone does not select cleaner suppliers. Climate procurement therefore needs green
> criteria and market-opening measures together, and single-bid rates in carbon-intensive CPV
> divisions should be a monitored indicator in the 2026 directive revision.

Display items: Fig. 1 (erosion, R1), Fig. 2 (green vs competition, R2), Fig. 3 (to build: within-tender
null + policy logic schematic), Table 1 (robustness ladder for R2).

## 3. Honest assessment of odds and remaining weaknesses

**Realistic odds at *Nature Sustainability*: low-to-moderate.** It is a measured, policy-relevant
"Analysis"-type paper, but neither result is a clean causal design. Reviewers will press on:

1. **R2 is observational.** Buyer fixed effects remove fixed buyer differences, but buyers may put green
   criteria on tenders they already expect to be contested. *Next step:* an event study of buyers' first
   use of green criteria (buyer × CPV panel; pre-trends in their prior single-bid rate), and
   specifications at the CPV-group level (4-digit) to tighten market definition.
2. **Green flags are self-reported** and under-reported. 13% flagged is below official GPP uptake
   estimates. Show this biases toward zero, or validate a sample against tender documents.
3. **Carbon is sector-level** (EXIOBASE, 40-entry crosswalk, single vintage). Present carbon as the
   "stakes" weight, not as measured emissions. Add a sensitivity check with a second MRIO (e.g. a
   Eurostat-based intensity, ρ = 0.82 already) for Fig. 1c.
4. **Value-based shares** use notified values with caps. Report count-based versions alongside (the trend
   is the same) and the cap sensitivity (€10m vs €50m: 17.2% → 25.4%).
5. **Why did competition erode?** We document it but cannot attribute it, and the Directive DiD is null.
   Candidate mechanisms to test descriptively: supplier exit and concentration, rising tender
   complexity, and buyer capacity. The ECA (Special Report 28/2023) documents the same decline, which
   supports R1. **Cite it, and position the novelty as the carbon lens plus the eForms green test.**
6. **Overlap with the *Scientific Data* descriptor.** Same Part A data and the same R3 worked example.
   Disclose it in the cover letter. R1's carbon-weighted trend and all of R2 are new.

**Fallback venues** if desk-rejected: *Nature Communications* or *One Earth* (same framing);
*Global Environmental Change*; *Environmental Research Letters*; *JEEM*/*JAERE* (more economics framing).

## 4. Reproduction

```bash
pip install duckdb pyarrow pandas statsmodels pyfixest matplotlib
export DEPOSIT=/path/to/zenodo_21176249        # procurement_awards_2012_2023.parquet, transposition_dates.csv
export EFORMS_DIR=/path/to/eforms_api
python scripts/revival/r1_competition_erosion.py      # R1 (~5 min)
python scripts/revival/r2_fetch_eforms_api.py         # ~40 min, TED Search API v3, no key needed
python scripts/revival/r2_parse_eforms.py
python scripts/revival/r2_green_vs_competition.py     # R2 (~10 min incl. 200 placebo draws)
python scripts/revival/r3_figures.py
```
The API pull (`eforms_can.parquet`, 25 MB) is not committed. Because TED can revise notices, it should be
frozen in a new Zenodo version before submission.
