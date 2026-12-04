# US federal procurement (FPDS via USAspending): checking three EU single-bidding findings

Built 2026-12-04. Scripts are in `/tmp/claude-0/s/850753382021/scratchpad/us_scripts/` (extract.py, run_all.sh, codes.py, build.py, analyze.py). Results: `us_results.json`. Logs: `analyze.log` (samples standalone_ge250k, idv_competed, orders_ge250k) and `analyze2.log` (standalone_ge25k, standalone_all).

## Data source
* USAspending award data archive (monthly full snapshots of FPDS contract transactions), snapshot date 2026-11-06:
  `https://files.usaspending.gov/award_data_archive/FY{YYYY}_All_Contracts_Full_20261106.zip` for FY2012–FY2025 (14 files, 0.87–1.92 GB zipped each, 57.2 M transaction rows in total).
  Bucket listing: `https://files.usaspending.gov/award_data_archive/?prefix=FY2020_All_Contracts`.
  The files were downloaded with plain curl, processed one CSV member at a time, and deleted after extraction.
* Column names follow the USAspending contract download data dictionary.

## Files
* `parquet/FY*_*.parquet`: every **base action** (`modification_number` made only of zeros) from each FY file, 61 selected columns (all award types, competed or not). 3.2 GB.
* `us_base_awards_competed.parquet`: the analysis file, with one row per `contract_award_unique_key` (earliest base action kept). It holds competed base awards only (`extent_competed_code` in A, D, F, CDO), restricted to standalone awards of any value, IDVs of any value, and orders/BPA calls with `base_and_all_options_value` ≥ $25k. 11.0 M rows.
* `rms_codes.json`: code-to-label map for `recovered_materials_sustainability_code`.
* `us_results.json`: all estimates (coefficient, clustered SE, nobs, number of clusters) and by-FY tables for each sample.

## Sample filters
* Fiscal year = `action_date_fiscal_year` of the base action, FY2012–2025.
* Competed: `extent_competed_code` in A (full and open competition), D (full and open after exclusion of sources, i.e. set-asides), F (competed under SAP), and CDO (competitive delivery order, a handful of rows). Excluded: B (not available for competition), C (not competed), G (not competed under SAP), E (follow-on to competed action), NDO, and missing.
* `number_of_offers_received` must be between 1 and 998. Values of 0, missing, or ≥999 (999 is used as a placeholder) are dropped.
* Samples (key in the JSON):
  * **standalone_ge250k (MAIN)**: definitive contracts and purchase orders (`award_type_code` D, B) with base_and_all_options_value ≥ $250k, which is above the simplified acquisition threshold and the closest analogue to above-threshold EU tenders. N = 200,474; 3,163 offices.
  * standalone_ge25k: the same award types, ≥ $25k. N = 1,260,358.
  * standalone_all: the same award types, value > 0. N = 6,945,428. Only the trend models were run on it, because of memory limits.
  * orders_ge250k: delivery orders and BPA calls (`award_type_code` C, A), ≥ $250k. N = 583,499. For orders, `extent_competed` is largely inherited from the parent IDV, and offers refer to the order (fair-opportunity) competition.
  * idv_competed: IDVs (IDCs, BPAs, GWACs, FSS, BOAs). N = 244,006. Cost growth is not computed because IDV values are ceilings.
* Office = awarding_agency_code + awarding_office_code. Market = first 4 characters of the PSC (`product_or_service_code`); NAICS-4 is used as an alternative.

## Green clause coding (`recovered_materials_sustainability_code`)
| code | label (FPDS) | green_any | green_spec | green_far |
|---|---|---|---|---|
| A | FAR 52.223-4 INCLUDED | 1 | 0 | 1 |
| B | FAR 52.223-4 AND FAR 52.223-9 INCLUDED | 1 | 0 | 1 |
| C | NO CLAUSES INCLUDED AND NO SUSTAINABILITY INCLUDED | 0 | 0 | 0 |
| D | ENERGY EFFICIENT | 1 | 1 | 0 |
| E | BIO-BASED | 1 | 1 | 0 |
| F | ENVIRONMENTALLY PREFERABLE | 1 | 1 | 0 |
| G | FAR 52.223-4 & ENERGY EFFICIENT | 1 | 1 | 0 |
| H | FAR 52.223-4 & BIO-BASED | 1 | 1 | 0 |
| I | FAR 52.223-4 & ENVIRONMENTALLY PREFERABLE | 1 | 1 | 0 |
| J | FAR 52.223-4 & BIO-BASED & ENERGY EFFICIENT | 1 | 1 | 0 |
| K | FAR 52.223-4 & BIO-BASED & ENVIRONMENTALLY PREFERABLE | 1 | 1 | 0 |
| L | FAR 52.223-4 & BIO-BASED & ENERGY EFFICIENT & ENVIRONMENTALLY PREFERABLE | 1 | 1 | 0 |
| M | FAR 52.204-4 & FAR 52.223-1 & 52.223-2 & 52.223-15 & 52.223-16 INCLUDED (FY2024–25 only, 1,168 base actions) | 1 | 1 | 0 |

FAR 52.223-4 is the recovered-material certification and FAR 52.223-9 is the estimate of recovered-material content. These are boilerplate clauses about recycled content. D–M record substantive sustainability requirements (energy efficiency, bio-based, environmentally preferable). Null or blank values are coded 0; they are very rare (0% in the standalone samples).
`epa_designated_product_code` (A meets requirements / B–D justification / E not required) is kept in the parquet files but not used.
Shares in the main sample: green_any 6–11% per year, green_spec 3–9%.

## Variables
* single = 1[number_of_offers_received == 1]. logoff = ln(number_of_offers_received).
* Cost growth. Award-level totals as of 2026-11-06 are compared with the values on the base action. Only awards whose `period_of_performance_current_end_date` < 2026-06-30 are used, and both values must be > 0. Each measure is winsorized at the 1st/99th percentile within the sample.
  * cg_ceiling = ln(potential_total_value_of_award / base_and_all_options_value on the base action). This is growth beyond the original ceiling (base + all options) and is the **main measure**.
  * cg_current = ln(current_total_value_of_award / base_and_exercised_options_value on the base action). This includes option exercises.
  * cg_oblig = ln(total_dollars_obligated / federal_action_obligation on the base action).
  * overrun = 1[cg_ceiling > ln 1.01].
  * Checks run: `potential_total_value_of_award`, `current_total_value_of_award` and `total_dollars_obligated` in the transaction file are award-level cumulative totals. They differ from the base-action values for about 17% of FY2014 standalone awards.
  * **These are cost/scope growth after award, not a bid-versus-estimate price.** FPDS has no engineer's estimate or reserve price.
* carbon = NAICS 2-digit in {21, 22, 23, 31, 32, 33, 48, 49} or NAICS 562.
* fy_c = FY − 2012.

## Models
All models are linear probability or OLS models estimated with pyfixest 0.70.1. Standard errors are clustered by awarding office (CRV1). pyfixest drops singleton fixed-effect cells, so N is lower with the office×PSC4×FY fixed effects.
1. Trend: single ~ fy_c, both raw and with office×PSC4 cell fixed effects (also office×NAICS4). There is also a version with FY dummies (i(fy, ref=2012)) and a version for FY2012–2023 only.
2. Green clauses: single (and logoff) ~ green, first with office×PSC4×FY fixed effects, then with office FE + PSC4×FY FE. Variants add ln(value) and use office×NAICS4×FY.
3. Cost growth: cg ~ single and cg ~ green, with the same fixed effects.
4. Heterogeneity: green + green×carbon (and single + single×carbon for cost growth), with office×PSC4×FY fixed effects.

## Key results (estimate (SE), N)
Units are probabilities, so 0.01 = 1 percentage point; cost growth is in log points.

**1. Trend in single-offer share (pp per year)**
| sample | raw | within office×PSC4 | within office×PSC4, FY12–23 |
|---|---|---|---|
| standalone ≥$250k (main) | +0.28 (0.22), 200,474 | +0.24 (0.13), 170,520 | +0.53 (0.17), 142,581 |
| standalone ≥$25k | +0.30 (0.13) | +0.51 (0.10), 1,153,703 | +0.59 (0.11) |
| standalone, all values | +0.65 (0.42) | +0.58 (0.14), 6,748,017 | +0.60 (0.15) |
| orders ≥$250k | +0.50 (0.32) | +0.51 (0.11), 551,252 | +0.67 (0.12) |
| IDVs | +0.06 (0.26) | +0.24 (0.10), 226,585 | +0.21 (0.13) |

In the main sample, the raw single-offer share was 23.7% in FY2012 and 25.8% in FY2025, with a low of 21.1% in FY2013. The within-cell FY profile rises by about 4–5 pp between 2012 and 2019/2020/2023, then falls back slightly to +2.3 pp in 2024–25.
For the standalone all-values sample, the raw share went from 27.3% to 31.1%, with a peak of 33.1% in FY2024.

**2. Green clauses and single offer (main sample)**
| | office×PSC4×FY FE | office FE + PSC4×FY FE |
|---|---|---|
| green_any → single | −0.0049 (0.0116), 137,347 | −0.0221 (0.0056), 195,542 |
| green_spec → single | −0.0054 (0.0132) | −0.0171 (0.0063) |
| green_far → single | −0.0002 (0.0111) | −0.0200 (0.0079) |
| green_any → ln(offers) | +0.0065 (0.0284) | +0.050 (0.014) |

Robustness for green_any → single with office×PSC4×FY FE:
* with a ln(value) control: −0.0043 (0.0116)
* office×NAICS4×FY FE: −0.0137 (0.0084)
* standalone ≥$25k: −0.0043 (0.0055)
* orders ≥$250k: −0.024 (0.007)
* IDVs: −0.016 (0.009)

**3. Cost growth (main sample, completed awards, N ≈ 105k with office×PSC4×FY FE)**

Mean cg_ceiling is 0.022, and 19.4% of awards have ceiling growth above 1%. The median is 0.

| outcome | single (cell×FY FE) | single (office + PSC4×FY) | green_any (cell×FY) |
|---|---|---|---|
| cg_ceiling | +0.0093 (0.0029) | +0.0037 (0.0020) | +0.0059 (0.0049) |
| cg_current | +0.0086 (0.0047) | +0.0001 (0.0039) | +0.011 (0.012) |
| cg_oblig | +0.0083 (0.0068) | −0.0043 (0.0057) | +0.033 (0.013) |
| overrun | +0.0011 (0.0036) | −0.0095 (0.0029) | +0.020 (0.012) |

Other samples:
* ≥$25k: single → cg_ceiling +0.0016 (0.0011); green_any → cg_ceiling +0.0024 (0.0024), → cg_oblig +0.020 (0.007).
* Orders ≥$250k: single → cg_ceiling +0.0029 (0.0027), → cg_current −0.039 (0.005).

**4. Carbon-intensive sectors (main sample, office×PSC4×FY FE)**

56% of main-sample awards are in carbon-intensive NAICS. Their green_any share is 11.4%, against 6.2% in other sectors.
* single: green_any +0.0035 (0.023); green_any×carbon −0.0125 (0.0228).
* ln(offers): green_any −0.028 (0.066); ×carbon +0.051 (0.066).
* cg_ceiling: green_any +0.010 (0.010); ×carbon −0.0065 (0.011).
* cg_ceiling: single +0.011 (0.005); single×carbon −0.0025 (0.0057).

None of the interactions are significant in any sample.

## Caveats
* FPDS `number_of_offers_received` is self-reported by contracting officers and known to be noisy (for example, the 999 placeholder). For orders it measures fair-opportunity responses, and `extent_competed` is inherited from the IDV.
* The green indicator is a clause flag. It does not show green *award criteria* or an evaluation weight, so it is not the same concept as the EU green award criteria. A and B are boilerplate recovered-material clauses.
* Cost growth is not price. There is no buyer estimate in FPDS, so finding (b), single-bid awards being 13–16% more expensive relative to the estimate, **cannot be tested directly**. Here, single-offer awards show at most about 1% more post-award ceiling growth.
* Cost growth is measured on awards completed by mid-2026. Recent fiscal years are therefore selected toward short contracts; FY fixed effects absorb level differences only.
* Base award counts shift over time because of reporting changes: for example, GSA has 0.53 M base actions in FY2012, and the number of DoD orders ≥$250k drops sharply in FY2018. The within-cell trend is the preferred estimate.
* The SAT rose from $150k to $250k in FY2018. The main sample uses a constant nominal $250k cut-off, which is not inflation-adjusted.
* Singleton fixed-effect cells are dropped by pyfixest.
* The standalone_all sample only has trend models, because of memory limits.
