# OCDS global single-bidding panel (Open Contracting Partnership data registry)

Built 2026-12-04 from https://data.open-contracting.org/en/search/ (136 publications).
Purpose: test whether the rise in single-bidding seen in EU TED data (26% to 34%, 2012-2023) also shows up outside the EU.

## Files

| File | Contents |
|---|---|
| `ocds_country_year.csv` | publisher x year x category (goods/works/services/unknown/all). Columns: `n_with_bidcount`, `n_single`, `sb_share`, `mean_bidders`, `noncompetitive_share`, `n_total`, `n_with_method`, `n_noncompetitive`, `n_competitive` |
| `ocds_country_year_code.csv` | publisher x year x classification scheme x 2-digit code: `n` (competitive awarded tenders with a bidder count), `n_single`, `sb_share` |
| `ocds_method_details_by_year.csv` | publisher x year x `procurementMethod` x `procurementMethodDetails` (the national procedure name): awarded count, n with bidcount, sb_share, mean bidders. **Use this to check for composition shifts and definitional breaks.** |
| `ocds_trend_summary.txt` | output of the trend analysis: first-3 vs last-3 years, pooled slopes, composition-adjusted slopes |
| `publications_catalog.csv` | all 136 registry publications: title, date range, tender/tenderer/award counts from the registry page, the years available as JSONL, size |
| `ocds_processing_meta.json` | lines read per publisher and where the year came from (award date, contract date, tender date or release date) |
| `parts/` | per-file aggregates (JSON) that `combine.py` merges. Raw downloads were deleted after processing. |

Scripts are in `/tmp/claude-0/s/850753382021/scratchpad/ocds_scripts/` (the scratchpad may be cleared):
- `catalog.py` parses the registry pages.
- `profile.py` profiles fields on a sample.
- `runjob.sh` and `agg.py` download one yearly compiled-release `.jsonl.gz` and aggregate it by streaming.
- `combine.py` writes the CSVs.
- `analyze.py` computes the trends.

## Definitions (applied identically to every publisher)

- **Unit**: one compiled release (= one contracting process / OCID). Each yearly `.jsonl.gz` was processed; the registry assigns files to years by release date. Rows were re-assigned to years as follows.
- **Awarded**: the process has at least one award whose status is not `cancelled`, `unsuccessful` or `pending`. Kosovo publishes `award` instead of `awards`, and that field was accepted.
- **Year**: the earliest award date. If there is none, the earliest `contracts[].dateSigned`. If there is none, `tender.datePublished`, `tenderPeriod.startDate` or `tender.date`. Otherwise the release `date`. Years outside 2000-2026 were dropped. **2026 is a partial year** (data to roughly Sep-Nov 2026), and many publishers have partial first years.
- **Competitive**: `tender.procurementMethod` in {open, selective}. **Non-competitive**: {limited, direct}.
- **noncompetitive_share** = n_noncompetitive / n_with_method. The denominator is awarded processes with a non-null procurementMethod.
- **Bidder count**: the source differs by publisher (see table):
  - `ntend` = `tender.numberOfTenderers`
  - `tenderers` = number of distinct `tender.tenderers[]`
  - `bidstat` = `bids.statistics[measure=bids]`. The tender-level value is used if there is one; otherwise the maximum over lots.
- **sb_share** = share of competitive awarded processes with bidder count == 1, among those with bidder count >= 1. Counts of 0 or missing are excluded.
- **mean_bidders**: the mean over the same set, with each count capped at 100. A few publishers have absurd outliers.
- **Category**: `tender.mainProcurementCategory` (Kyrgyz-style product/work/service are mapped). A missing value is `unknown`. `all` = every category.
- **Codes**: the first item in `tender.items[]` that has a usable classification. Fallbacks are `tender.classification`, then award items.
  - CPV: the first 2 digits (division).
  - UNSPSC: the first 2 digits (segment, 10-95).
  - Peru's CUBSO and Paraguay's DNCP catalogue are UNSPSC-based (8-digit UNSPSC prefix), so they are mapped to the UNSPSC segment and labelled `UNSPSC(CUBSO)` and `UNSPSC(catalogoNivel5DNCP)`.
  - Ecuador uses UN CPC, so the CPC 2-digit division is kept under scheme `CPC`.
  - Code table rows cover competitive processes with a bidder count only.

## Publishers used

| Publisher (label) | Registry id / URL | Country | Bidder field | Usable full years* | Notes / caveats |
|---|---|---|---|---|---|
| DOM_DGCP | /en/publication/22 | DOM | ntend | 2016-2025 | Nearly all processes are tagged `open`, even "Procesos de Excepción". Single bidding is dominated by "Compras por Debajo del Umbral" (~85% SB). The fall in 2016-19 is partly composition: excepción processes fell from 8k to 2k. Within-procedure slope -0.55 pp/yr. |
| PRY_DNCP | /en/publication/63 | PRY | ntend | 2013-2025 | "Contratación Directa" is a competitive low-value procedure in PY and is tagged `open`. **A new procurement law (procedure names change to "Menor cuantía nacional" etc. in 2024-25) creates a break at the end.** 2010-2012 have almost no bidder counts. |
| ECU_SERCOP | /en/publication/110 | ECU | ntend | 2015-2025 | About 85% of releases have no award/tender date, so the year comes from the release date (see meta). Catalogue and direct purchases are `direct` with nb=1. The competitive set is mainly Subasta Inversa Electrónica and Menor Cuantía. Total volume falls sharply after 2018. |
| PER_OSCE | /en/publication/135 | PER | ntend | 2005-2013 only | **Severe definitional break in 2014.** SEACE v2 labels (upper case) and SEACE v3 labels (title case) coexist in 2014. For the same procedure in the same year, "Licitación Pública" SB is 56% (v2) vs 8% (v3), and mean count jumps from 2.3 to 10.8. After 2014 the count behaves like *registered participants*, not bids (2024: Licitación Pública SB 0.5%, mean 26). Use only 2005-2013 (2008 has an anomalous Menor Cuantía surge). |
| GTM_Guatecompras | /en/publication/142 | GTM | ntend | 2020-2025 | Publication starts in 2020. All processes are tagged `open` (noncompetitive_share = 0 is an artefact). Dominated by "Compra Directa con Oferta Electrónica". |
| CHL_ChileCompra_hist | /en/publication/10 | CHL | tenderers | 2013-2021 | Only licitaciones (all `open`/`selective`), so noncompetitive_share = 0 is an artefact. Awards back to 2013, but the source covers releases from Dec 2018, so earlier years may be selected. |
| CHL_ChileCompra_API | /en/publication/144 | CHL | tenderers | 2022-2025 | A different feed that includes direct purchases. **Not spliced with the historic feed**; treat as a separate series. |
| CAN_Quebec_SCT | /en/publication/79 | CAN (Québec, subnational) | ntend | 2011-2025 | Volume rises about 30x from 2011 to 2021 (coverage expansion). noncompetitive_share jumps in 2020 because "gré à gré" contracts were added. |
| GEO_SPA | /en/publication/24 | GEO | tenderers | 2011-2018 | All e-tenders, tagged `open`. The year comes from the contract date. The data ends in Jun 2019. |
| XKX_PPRC | /en/publication/115 | XKX (Kosovo) | tenderers | 2017-2025 | `award` is misspelled in the source; it was handled. |
| RWA_RPPA | /en/publication/145 | RWA | ntend | 2017-2025 | Small N (~3-4k per year). Many `numberOfTenderers`=0 are excluded. |
| GBR_FTS | /en/publication/41 | GBR | bidstat | 2021-2025 | Find a Tender starts after Brexit (2021). **The Procurement Act 2023 regime from 24 Feb 2025 changes the notice types**: awarded volume doubles and noncompetitive_share goes from 18% to 69% in 2025. Many tender and award notices sit under different OCIDs, so not every award links to its bid statistics. |
| NGA_BPP | /en/publication/64 | NGA | ntend | 2018-2024 | Federal (BPP) only. Small and noisy; coverage is uneven. |
| PAN_DGCP | /en/publication/120 | PAN | ntend | 2020-2022 | Bidder counts are present only for 2020-2022 (too short for a trend). |
| GHA_PPA, ZMB_ZPPA | /en/publication/85, /3 | GHA, ZMB | ntend | (2023-25) | Very few competitive awarded processes (GHA <300 per year). ZMB is about 95% `limited`. Included in the CSV, **not used in trend estimates**. |
| AUS_AusTender | /en/publication/19 | AUS | none | 2013-2025 | No bidder counts. Used only for noncompetitive_share (limited tender share). 2004-2012 is a coverage ramp-up. |
| KEN_PPRA | /en/publication/147 | KEN | none | 2018-2025 | noncompetitive_share only. |
| UGA_PPDA | /en/publication/130 | UGA | none | 2019-2025 | noncompetitive_share only. `bids.details` exists mainly for 2019-20, so bid counts are not used. |

*"Usable full years" = years inside the publication window with at least 200 competitive processes that have a bidder count. These windows are used in `analyze.py`. The CSV keeps all years.

Downloads are yearly files from `https://data.open-contracting.org/en/publication/<id>/download?name=<year>.jsonl.gz` (served from fastly.data.open-contracting.org). Nothing was refused or blocked.

## Publishers screened but not used

- **Ukraine Prozorro (154)**: no bulk download. The registry points to the API (hundreds of GB).
- **Colombia SECOP (61)**: 5.4 GB. Most records are `direct`, and almost no bidder counts are present (571k tenderers for 11.5M processes).
- **Moldova MTender (34)**: compiled releases are split across plan, tender and award OCIDs; bid details are almost absent in the samples.
- **Kyrgyzstan (29)**: one year only.
- **Tanzania (152)**: `numberOfTenderers` is always 0.
- **Germany BMI (136)**: `numberOfTenderers` is mostly 0.
- **Honduras ONCAE (122)**: bidder lists are rare; dominated by convenio marco and compra menor.
- **Uruguay (42/43), Brazil (153/157), UK Contracts Finder (128), Indonesia ICW (101), Italy ANAC (117), Croatia NN (80)**: no bidder counts.
- **All ~40 DIGIWHIST "OpenTender" publications (EU plus NO/CH/GE/MK/RS/UK)**: `bids.details` hold only winning bids, and `bids.statistics[bids]` is rarely populated. The EU is already covered by TED.
- **Mexico**: only small state transparency institutes.
- **Nigerian states**: tiny.

## Headline results (see `ocds_trend_summary.txt`)

Single-bid share among competitive awarded processes, first-3 vs last-3 usable years (weighted by N):

| Series | Years | N with bid count | First 3 | Last 3 | Δ pp | Own slope pp/yr | Within-procedure slope (n-wtd) |
|---|---|---|---|---|---|---|---|
| DOM_DGCP | 2016-25 | 476k | 77.7 | 66.4 | -11.3 | -1.40 | -0.55 |
| PRY_DNCP | 2013-25 | 121k | 39.8 | 34.8 | -5.0 | -0.86 | -1.00 |
| ECU_SERCOP | 2015-25 | 236k | 34.3 | 22.5 | -11.8 | -1.47 | -1.33 |
| PER_OSCE (v2 only) | 2005-13 | 817k | 78.9 | 67.2 | -11.7 | n/a | -1.90 |
| GTM_Guatecompras | 2020-25 | 1.05M | 55.0 | 57.9 | +2.9 | +1.00 | +1.50 |
| CHL hist | 2013-21 | 1.14M | 18.0 | 20.3 | +2.2 | +0.33 | +0.19 |
| CHL API | 2022-25 | 417k | 20.9 | 20.7 | -0.2 | +0.15 | -0.09 |
| CAN_Quebec | 2011-25 | 112k | 16.2 | 20.7 | +4.5 | +0.39 | +0.57 |
| GEO_SPA | 2011-18 | 175k | 57.0 | 47.6 | -9.5 | -1.95 | -1.92 |
| XKX_PPRC | 2017-25 | 37k | 21.0 | 26.8 | +5.8 | +1.16 | +1.22 |
| RWA_RPPA | 2017-25 | 30k | 17.7 | 14.6 | -3.2 | -0.57 | (one cell) |
| GBR_FTS | 2021-25 | 58k | 23.5 | 14.1 | -9.4 | -4.12 | -4.53 |
| NGA_BPP | 2018-24 | 16k | 40.8 | 46.5 | +5.7 | +2.09 | +2.21 |

Pooled within-series (fixed-effect) OLS slope of the SB share, in pp/year, with jackknife-over-series SE:
- All usable series (Peru 2005-13 only): **-0.43 (SE 0.40)**, 14 series.
- Excluding Peru: -0.33 (0.40).
- The 2012-2023 window: -0.40 (0.55).
- Core ≥6-year national series: -0.47 (0.42).
- Composition-adjusted (publisher × procedure-type cells): -0.21 unweighted and -0.47 n-weighted. The mean of per-publisher slopes is -0.08; 7 of 13 are negative.
- For comparison, the EU benchmark is about +0.7 pp/yr.

**Interpretation**: outside the EU there is no common upward drift in single bidding. The pooled slope is slightly negative and not significant, and countries split roughly evenly. Rising series include Guatemala, Kosovo, Québec, Nigeria and Chile (weakly). Falling series include the Dominican Republic, Ecuador, Paraguay, Georgia, Rwanda, the UK and old-system Peru.

## Main caveats

1. Bidder-count definitions differ: `numberOfTenderers`, the length of the tenderers list, or bid statistics. Some publishers may count registered participants rather than offers (clearly Peru after 2014). **Compare trends within series, not levels across countries.**
2. Coverage breaks can mimic trends:
   - Peru 2014 (system change).
   - The UK in Feb 2025 (Procurement Act).
   - Paraguay in 2024-25 (new law and procedure names).
   - The Chile feed switch in 2022.
   - Québec's coverage expansion from 2018 to 2021.
   - Ecuador's falling volume and release-date year assignment.
   - Guatemala starting in 2020.
   - Georgia ending in mid-2019.
3. `procurementMethod` mapping is publisher-specific. Several publishers tag everything as `open` (DOM, GTM, GEO, CHL hist, PRY), so noncompetitive_share is only comparable within a publisher, and is 0 by construction for some.
4. Single-bid share is per contracting process (OCID), not per lot. The EU TED indicator is usually per lot or contract award.
5. Only competitive processes enter `sb_share`. A shift of purchases from competitive to direct methods changes the composition of the competitive pool. Compare with `noncompetitive_share`: it rose in Québec (62% to 72%), the UK (18% to 49%) and Chile API (71% to 74%), and fell in Ecuador (44% to 30%).
