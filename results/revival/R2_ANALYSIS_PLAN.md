# R2 analysis plan — eForms green criteria vs. competition (locked before the full-sample run)

**Written:** 2026-12-04, after fetching 2024-01..2024-05 only. A first look at those five months was
taken (green flag vs single-bid, within-buyer coefficient −0.020, SE 0.012; price-only +0.041). That
look is disclosed here; the specification below is fixed *before* months 2024-06..2025-12 are analysed
and will not be changed after seeing them. Anything added later is labelled exploratory.

## Data
TED Search API v3, notice types `can-standard` + `can-social` (Directive 2014/24 award notices),
publication dates 2024-01-01..2025-12-31, eForms fields only (legacy-form notices dropped).
Unit: **single-lot award notices** (one lot, one LotResult) with a reported count of received tenders
(BT-759, type `tenders`, falling back to `t-esubm`), 1 ≤ tenders ≤ 200.

## Treatment
`green` = any of: strategic procurement BT-06 = `env-imp`; green-procurement impact BT-774 ≠ none;
green-procurement criteria BT-805 ≠ none. Components reported separately: BT-06 env-imp; BT-805
EU/national GPP criteria; BT-774 climate-mitigation; and (non-green comparator) price-only award (BT-539).

## Outcome
Primary: single bid (tenders == 1). Secondary: log(tenders).

## Primary specification (ONE test)
Linear probability model, `sb ~ green | country×CPV-division×procedure-type + dispatch-month +
value-decile + buyer`, SEs clustered by buyer. Two-sided test at 0.05. Primary hypothesis H0: no
association. A positive coefficient means green criteria coincide with thinner competition.

## Pre-specified secondary
1. Heterogeneity: `green × high-carbon` (EXIOBASE weight > 0.40 kg CO2e/USD).
2. Without buyer FE (between-buyer contrast).
3. Leave-one-country-out (DE is ~30 % of notices); country-equal weights.
4. All notices incl. multi-lot, outcome = share of lot results with one tender, notice-level flags.
5. Placebo: green flag permuted within country×CPV cells (200 draws) — permutation p for the primary coefficient.
6. Descriptive: share of green-flagged awards that received one tender, by carbon tercile.

## Interpretation limits (stated regardless of result)
Observational; the flags are buyer-reported and may be under-reported; buyer FE removes time-invariant
buyer selection but not tender-level selection of where buyers apply green criteria.
