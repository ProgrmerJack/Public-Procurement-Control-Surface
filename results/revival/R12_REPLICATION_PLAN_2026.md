# R12 — Pre-registered held-out replication on 2026 eForms data (locked before fetching 2026 data)

**Written and committed:** 2026-12-04, before any 2026 contract-award notice was downloaded. No analysis of 2026 award data has
been done. (The only 2026 records touched so far are 2026 notices that report Clean Vehicles Directive vehicle counts, R11.
They are a different, small subset and were not used for any test below.)

## Data
TED Search API v3, notice types `can-standard` + `can-social`, publication dates 2026-01-01..2026-11-30, eForms fields
exactly as in `scripts/revival/r2_fetch_eforms_api.py`. Parsing: `r2_parse_eforms.py`. Unit: single-lot award notices with
1–200 tenders. **Only buyers in EU/EEA countries.**

## Hypotheses and tests (two-sided α = 0.05 unless stated; one test each)

**H1 (replicates R2 primary).** Green-flagged tenders are not more likely to get a single bid.
- *Model:* `sb ~ green | country×CPV2×procedure + month + value-decile + buyer`, SEs clustered by buyer.
- *Prediction:* coefficient ≤ 0. *Confirmed if* the upper 95% CI bound is < +1.0 pp.

**H2 (replicates R8 complementarity; was exploratory, now confirmatory).** Green criteria raise the probability that the
winner is a demonstrably greener firm in contested tenders, but not in single-bid tenders.
- *Outcome (primary):* winner name matches the SBTi registry (`Data/external/sbti_companies.csv`, normaliser in
  `scripts/eforms_competition/g2_match_greenness.py`).
- *Model:* `y ~ green + sb + green:sb | same FE`.
- *Confirmed if* `green` (the effect in contested tenders) > 0 with one-sided p < 0.05, **and** `green + green:sb`
  (the effect in single-bid tenders) is smaller than `green`, i.e. `green:sb` < 0, one-sided p < 0.10.
- *Secondary outcome (pre-specified, reported regardless):* the winner matches any registry in
  `/home/user/zdata/registries/green_suppliers.csv` (SBTi ∪ EMAS ∪ EU Ecolabel ∪ EU ETS, as assembled before the 2026 fetch).

**H3 (replicates R6 price).** Single-bid awards are more expensive relative to the buyer's estimate.
- *Model:* `log(lowest tender / estimate) ~ sb | FE`.
- *Confirmed if* the coefficient > 0.05 with p < 0.05.

## Reporting
All three results are reported whatever they show, next to the 2024–25 estimates. No changes to specifications after the
2026 data are fetched. Anything added later is labelled exploratory.
