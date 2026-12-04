# Green-supplier registries (built 2026-12-04)

`green_suppliers.csv` — one row per firm per signal, for matching to public-contract winners.

Columns: `signal, name, name_norm, country_iso2, company_id, extra`
- `name_norm`: uppercase -> non `[A-Z0-9 ]` to space -> drop legal-form tokens
  (GMBH AG SE SA SPA SRL LTD LIMITED PLC BV NV OY OYJ AB AS APS SP Z OO SARL SAS GROUP GROUPE HOLDING KFT ZRT DOO EOOD AD INC CORP CO COMPANY KG MBH SCA SNC BT)
  -> collapse whitespace; rows with len(name_norm) < 4 dropped (583 dropped).
  `extra.name_norm_ascii_folded` holds the same normaliser applied after accent folding (Jülich -> JULICH rather than J LICH).
- `company_id`: typed, pipe-separated: `VAT:...` (Ecolabel), `NAT:...` (national company registration no. as typed in the EU registry), `LEI:...` (ETS, SBTi). Empty if unavailable.
- `extra`: JSON (product groups, NACE, emissions by year, status …).

Build script: `/tmp/claude-0/s/850753382021/scratchpad/reg_scripts/build_green_suppliers.py` (run `python3 -I`). Raw downloads in `raw/`.

## Sources

| signal | source | URL | data date | coverage |
|---|---|---|---|---|
| EMAS | EC EMAS public register (REST JSON behind webgate.ec.europa.eu/emas2/public/registration/list) | https://webgate.ec.europa.eu/emas2/public/rest/registration/list | downloaded 2026-12-04 (live register) | 4,453 registered organisations, 27 countries. Name, country, EMAS reg. no., NACE (Rev.2 and 2.1), size, employees, sites. **No VAT/company ID in register.** Contact person/e-mail/phone stripped from raw copy. |
| EU_Ecolabel | EU Ecolabel products export (ECAT; data.europa.eu dataset `eu-ecolabel-products`) | https://publicstorage.data.env.service.ec.europa.eu/ecolabel/exports/most-recent-export.csv | extract_date 2026-12-04 | 93,450 products/services, 2,550 licence-holder companies, 49 countries; aggregated to company x country x VAT; VAT present for ~93% of product rows. All licences currently valid (min expiry 2027-02-28). |
| EU_ETS | EU Union Registry public data downloads (index: https://union-registry-data.ec.europa.eu/api/data-download): `operators_daily.csv.gz` (installations + current account holder, company reg. no., LEI) and `operators_yearly_activity_daily.csv.gz` (verified emissions 2005-2025) | https://dlsclimabi.blob.core.windows.net/public-data/eutlpublic_prod/extracts/_all_extracts/operator/operators_daily.csv.gz ; .../operators_yearly_activity/operators_yearly_activity_daily.csv.gz | snapshot 2026-12-03/04 | 25,098 installations / aircraft / maritime operators; aggregated per account holder (name x country x reg.no x LEI). Verified emissions summed per holder and year (2005-2025). |
| EU_ETS (NACE) | euets.info EUTL bulk, Oct 2024 version (installation.csv nace_id) | https://euets-info-public.s3.eu-central-1.amazonaws.com/eutl_2024_202410.zip | EUTL 15.1.3 (2024-10-03) | NACE for ~11.9k of the ETS holders (stationary installations only). |
| SBTi | repo copy `Data/external/sbti_companies.csv` (SBTi target dashboard) | sciencebasedtargets.org | date_updated max 2026-04-02 | 14,366 companies (global); copied as-is with status in extra. |

Not included: CDP A List (shown only in an embedded web widget; CDP terms restrict use of scores to internal non-commercial use without consent), B Corp directory (no public CSV without login).

## Counts per signal

| signal | rows | unique_name_norm | rows_with_company_id |
|---|---|---|---|
| EU_ETS | 17700 | 17395 | 17040 |
| SBTi | 14034 | 14002 | 3985 |
| EMAS | 4270 | 4232 | 0 |
| EU_Ecolabel | 2542 | 2515 | 2026 |

Rows in Europe (EU27+EEA+GB+CH): EMAS 4270, EU_ETS 14352, EU_Ecolabel 2481, SBTi 6746

## Counts per country (Europe; full table incl. non-European countries in `counts_by_country.csv`)

| country_iso2 | EMAS | EU_ETS | EU_Ecolabel | SBTi | total |
|---|---|---|---|---|---|
| DE | 1281 | 2794 | 225 | 882 | 5182 |
| IT | 1161 | 1594 | 501 | 335 | 3591 |
| GB | 0 | 1086 | 20 | 1761 | 2867 |
| ES | 769 | 1184 | 250 | 276 | 2479 |
| FR | 10 | 1014 | 512 | 620 | 2156 |
| NL | 3 | 640 | 75 | 469 | 1187 |
| AT | 287 | 309 | 345 | 99 | 1040 |
| SE | 5 | 353 | 38 | 537 | 933 |
| PL | 69 | 657 | 59 | 59 | 844 |
| DK | 1 | 353 | 73 | 342 | 769 |
| BE | 49 | 426 | 38 | 249 | 762 |
| GR | 36 | 645 | 26 | 22 | 729 |
| SK | 322 | 257 | 2 | 5 | 586 |
| FI | 5 | 274 | 10 | 222 | 511 |
| CZ | 28 | 416 | 36 | 22 | 502 |
| NO | 0 | 297 | 8 | 166 | 471 |
| PT | 43 | 324 | 34 | 68 | 469 |
| CH | 2 | 56 | 36 | 289 | 383 |
| RO | 15 | 261 | 36 | 15 | 327 |
| IE | 1 | 156 | 3 | 146 | 306 |
| HU | 26 | 222 | 5 | 16 | 269 |
| BG | 16 | 206 | 7 | 11 | 240 |
| SI | 9 | 130 | 76 | 10 | 225 |
| CY | 91 | 96 | 0 | 4 | 191 |
| LT | 3 | 147 | 5 | 19 | 174 |
| LV | 0 | 125 | 7 | 3 | 135 |
| HR | 3 | 92 | 26 | 11 | 132 |
| LU | 8 | 56 | 6 | 56 | 126 |
| MT | 1 | 96 | 13 | 6 | 116 |
| EE | 26 | 61 | 9 | 8 | 104 |
| IS | 0 | 17 | 0 | 14 | 31 |
| LI | 0 | 8 | 0 | 4 | 12 |

## Caveats
- EU_ETS is a *coverage/intensity* signal, not a greenness label: it flags regulated emitters and gives verified tCO2e by year (`extra.verified_emissions_tco2e_by_year`) so intensity can be computed with turnover. Emissions of all years are attributed to the *current* account holder (installations change hands). Holder groups include aircraft & maritime operators (`extra.is_aircraft_or_maritime`), many non-European (MH, LR, SG …). `has_installation_active_2024plus` marks holders with an installation still emitting.
- `NAT:` company numbers are as typed by registries (e.g. "HRB 4131 Düren", "0149041-9"); normalise per country before ID matching. Some LEIs are malformed in source.
- SBTi includes 1,190 'Commitment removed' rows and 2,505 'Committed' (no validated target) — filter on `extra.near_term_status` as needed. Only ~28% have LEI; none have VAT.
- EMAS: 226 organisations have a next environmental-statement date before 2026 (possibly lapsed/overdue but still listed). EMAS is concentrated in DE/IT/ES/AT/SK; FR, NL, Nordics nearly absent.
- Normaliser quirks (kept exactly as specified): accented letters become spaces (use `name_norm_ascii_folded` as a fallback key); dotted forms like "S.r.l."/"S.p.A."/"S.A." become single letters ("S R L") and are not removed; long-form legal names ("Gesellschaft mit beschränkter Haftung"), LLC, PTE, SL, SRO, OU etc. are not removed.
- Ecolabel VAT numbers are as entered by licence holders (some truncated / non-EU formats such as CHE-…).
