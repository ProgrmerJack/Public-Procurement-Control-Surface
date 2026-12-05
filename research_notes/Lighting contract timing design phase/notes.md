# R50 design phase (outcome masked): electricity contract timing, French communes (run 2026-12-05)

Script: `scripts/revival/r50_design_phase.py` (`python3 -I ... all`). Results: `results/revival/r50_design_phase.json`. Working files: `/home/user/zdata/fr_lighting/contracts/` and `.../metered_scout/`.
Labels: FILE = read from a file on disk by the script; OPENED = page or API response opened in this run; SEARCH = web search summary only; NOT VERIFIED = not checked.
No night-light, radiance, switch-off or class-code data and no `r49*` file was opened or loaded; the script contains no path to the outcome folder (FILE: grep of the script).

Interpretations fixed before the numbers were seen (also in the JSON, `pre_stated_interpretations`):
notification date = DECP `dateNotification`, TED contract award date (else dispatch), eForms conclusion date (else dispatch); supply start = given start date if within -12/+36 months of notification, else the notification date; end = given end, else start + duration; cohort R = an award with start 2022-07-01..2023-06-30; cohort L = an award notified before 2021-09-01 with end on or after 2023-12-01; a commune in both is "conflict" and in neither cohort; rule 4 is judged on the text rule and needs at least 30 classified awards (fewer = "not decidable" = FAIL), the DECP structured price-type field is shown beside it. Stop rules were not changed.

## 1. Contract table (6,509 rows; 1,973 distinct buyer SIRENs)
Sources (FILE): TED contract-award files 2017-2023 (`tedcsv/can_*.parquet`, French buyers, CPV 0931 main, or additional CPV 0931 on a supplies notice); French eForms notices 2024-2025 (462 notices fetched by me from the public TED Search API v3, saved as `contracts/ted_api_fr_0931_can_2024_2025.jsonl`, because the held eForms files lack title, description, quantity and dates; 17 legacy-format notices dispatched 2023-12 skipped); DECP (`decp-2019.json`, `decp-global.json`, main CPV 0931: 8,642 records, 6,714 after de-duplication on buyer + id and on buyer + date + amount + object).
Excluded as not electricity supply: TED supply-type rule (159 non-supply-type main-CPV rows, 94 additional-CPV rows with no electricity wording), works/equipment wording with no supply wording (TED 117, eForms 90, DECP 1,194), DECP objects with no electricity wording (955). Unit = one award (notice x lot for TED/eForms, one record for DECP).
Cross-source duplicates removed: 232 (same buyer SIREN, date within 90 days, value within 3%; or date within 30 days when a value is missing); TED/eForms rows without a valid SIREN cannot be matched and may duplicate a DECP row (NOT VERIFIED how many).

| | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | total |
|---|---|---|---|---|---|---|---|---|---|
| commune | 103 | 167 | 230 | 291 | 333 | 423 | 648 | 529 | 2,724 |
| intercommunal body | 35 | 62 | 91 | 118 | 144 | 165 | 230 | 212 | 1,057 |
| energy syndicate | 22 | 102 | 55 | 75 | 49 | 69 | 121 | 75 | 568 |
| other syndicate | 10 | 23 | 20 | 25 | 25 | 58 | 61 | 71 | 293 |
| other | 150 | 190 | 280 | 231 | 246 | 245 | 271 | 254 | 1,867 |
| all | 320 | 544 | 676 | 740 | 797 | 960 | 1,331 | 1,141 | 6,509 |

By source: DECP 4,332 primary rows (4,100 DECP only; 156 also in TED, 76 also in eForms), TED CAN 1,762, eForms 415. Nature: contract 4,344, framework 1,752, subsequent contract 399, partnership 14. Lots: 1,425 rows from multi-lot notices.
Buyer type is set from the SIREN: commune list (OFGL + Sirene 7210) 2,436 rows; BANATIC groupement nature 1,570; Sirene legal category (OpenDataSoft mirror, 591 SIRENs looked up, `contracts/sirene_legal_category_lookup.csv`) 1,296; name regex only where no valid SIREN: 1,202 rows (used for the table only, never for cohorts). Energy syndicate = BANATIC competence 1005 or "energy" in the Sirene legal name.
Field coverage (share of all rows; plan population = commune + intercommunal + energy syndicate, 4,349 rows): buyer SIREN 81.5% (87.2%); name 37%; notification date 100%; duration 70% (77.7%), all given in the source except a few derived from given start and end; start date given 2.6% (170 rows), end date given 1.6% (101), end computed otherwise; value 94% (96%), of which not a framework ceiling and not above EUR 1e9: 86.5%; volume 0.4% (28 rows); price form from text fixed or indexed 0.3% (20 rows); DECP structured price type 66% (74%). Duration quartiles 11 / 12 / 24 / 36 / 48 (p10, p25, p50, p75, p90 months); 133 direct-commune rows have a duration of 1 month. DECP durations over 120 or at or below 0 months set missing (11 rows).
SIREN to INSEE: by lookup table (OFGL), because the structural rule ("21" + department + number + check digit gives INSEE = department + SIREN[5:8]) holds for only 29,590 of 34,408 communes (86.0%); never by name. TED legacy notices carry a valid SIREN in 712 of 1,762 rows (938 missing, 112 wrong length). Communes-nouvelles SIRENs start 2000.

Price form (text rule, `FIXED_PAT` / `INDEX_PAT` / negated-index phrases in the script): fixed = "prix ferme/fixe/figé/bloqué/garanti", "tarif ferme/fixe", "offre à prix ferme/fixe", "ferme et définitif", "non révisable/sans révision/non indexé" (negated index counts as fixed); indexed = word "index...", "révisable(s)", "révision", "prix de marché", "spot", "cotation", "EPEX", "prix variable", "formule de prix/d'actualisation/de révision", "prix évolutif/mobile/indexé", "marché de gros", "CAL xx", "cours de bourse"; both or neither = unclear. Result: fixed 3, indexed 17, unclear 6,489 (no price word 6,240 rows, no text 249). The first draft of the rule matched "révision" inside "prévisionnelle" and counted bare "ARENH" as indexed; both found in the hand check and fixed before the final run (sample re-drawn and re-labelled after the fix).
Hand check (labels in `contracts/hand_check_price_form_labels.json`, my own reading of each displayed text): 40 random rows with text: 40 of 40 states no price form, the rule says unclear for all 40, error 0/40 (this sample cannot show recall, no row had a price word). All 20 rows the rule classified (fixed or indexed): 1 error (a "bloc + spot" lot read as unclear; the rule said indexed), 5% (1/20). The 16 "indexed" rows are mostly lot titles ending in "index" (for example the Ain group lots); that "index" means an indexed-price offer is my reading, NOT VERIFIED; six of these rows carry a DECP structured value of "ferme" and one "indexed".
DECP structured field (rows with a value): fixed 2,180, indexed 1,581, actualisable 500, mixed 35. In DECP "formePrix" means unit/lump-sum in the newer file; the fixed/indexed field is `typesPrix` (new file) or `formePrix` (old file). Whether the structured field is filled by default by some platforms is NOT VERIFIED.
Volume: stated MWh/GWh/kWh in text accepted only if a single figure, not a threshold, not "36 kWh" (a 36 kVA slip), and with a stated period (per-year figures multiplied by duration); rejections: threshold 24, several figures 20, per-year without duration 21, period not stated 11, 36 kWh 10. eForms quantity fields: 8 usable; 12 not converted (units MAW, KTM, HUR).
VAT convention of TED/DECP values: NOT VERIFIED (not needed for the ratio if constant across years).

## 2. Cohorts (rule 1 definitions)
Set (a) = awards of single-buyer notices whose buyer SIREN is a commune (2,404 rows, 1,029 communes). Set (b) verified = communes named in the notice itself as co-buyers (400 multi-buyer rows; 1,108 commune-like names; 313 resolved, by SIREN where the eForms notice lists it, else by exact name inside the lead's department with a single match and agreeing town; 656 unresolved because the lead has no SIREN or department, 139 with no unique match) plus syndicate-website lists (none found). Flagged territory set = every BANATIC member commune of an energy syndicate that is a buyer.

| Set | R: independent buyers | R: communes | L: independent buyers | L: communes | conflict communes |
|---|---|---|---|---|---|
| (a) direct buyers | 228 | 228 | 36 | 36 | 14 |
| (b) verified (notice co-buyers) | 4 | 10 | 0 | 0 | 0 |
| (a) + verified (b), the rule-1 count | 231 | 237 | 36 | 36 | 14 |
| flagged territory only (not counted) | 14 syndicates | 4,314 | 0 | 0 | 618 |

Sensitivity (union): start +2 months R 208 communes / L 42; start +6 months R 180 / L 56; subsequent contracts dropped R 222 / L 35. Of the union's R awards 310 are DECP and 24 TED; all L awards are DECP.
Syndicate websites (OPENED with WebFetch, 15 largest energy syndicates by sum of capped award values, ranking recomputed in the script and equal to the scouted list): 0 of 15 publish a member list; SIPPEREC, TE13 (240 members), SDE35 (362), SIEML (233 electricity) give counts or a map without names; SDEEG, TE Mayenne and SDED returned HTTP 503; SDEM's host did not resolve from this session; SIEEEN redirects to a login page (not followed). Details and URLs in `contracts/syndicate_member_scout.json`. Two search summaries (SEARCH) say that membership is by council deliberation and that the member list is in annexes not found online.

## 3. First stage on price
Unit price = value / volume (EUR/MWh), only for awards that are not framework ceilings, with value up to EUR 1e9, and a total volume; trimmed outside EUR 10-2,000/MWh (2 awards). Computable: 20 of 6,509 awards (0.31%); 7 of 4,349 in the plan population (0.16%). Median (N; IQR) by half-year, strict volume rule: 2022H2 EUR 72 (4; 58-81, 1 buyer), 2023H2 63 (2; 61-65), 2024H1 315 (1), 2024H2 118 (5; 99-162, 4 buyers), 2025H1 100 (5; 68-100, 4 buyers), 2025H2 116 (1); every other half-year 2018H1-2025H2 has N = 0.
Window 2022-03..2022-12: 4 awards, 1 buyer, median 72; window 2020-01..2021-06: 0 awards. Ratio and F: not computable (F needs both windows and at least 3 buyers).
Sensitivity with an unchecked first stated figure in the text (mixes per-year, per-lot and threshold figures): 69 awards (1.1%), spike window 8 awards, 3 buyers, median 161; base window 2 awards, 1 buyer, median 551; ratio 0.29; F = 2.7 (n = 10, 4 clusters). Neither version supports a price series.
Metered scout (OPENED, `metered_scout/SOURCES.md`): Agence ORE open data (opendata.agenceore.fr; dataset "consommation-annuelle-d-electricite-et-gaz-par-commune", 3,787,334 rows, MWh by commune x year x operator, 2011-2025, detailed from 2018) and the Enedis portal (data.enedis.fr redirects to opendata.enedis.fr; "consommation-electrique-par-secteur-dactivite-commune", 3,763,258 rows). Sectors: residential, tertiary, industry, agriculture, unknown, plus two-digit NAF; public lighting is NOT a separate category. NAF 84 (public administration) has 13,853 commune-operator rows in 2021 (12,820 in 2018) against 35,064 residential rows; whether street lighting is inside NAF 84 is NOT VERIFIED. Sample saved (Calvados, 2019 and 2021, NAF 84). Catalogue and metadata endpoints answered 410/404; the dataset id came from a web search (SEARCH). No consumption was analysed after 2021 or by cohort.

## 4. Balance (region fixed effects, standardised difference of R minus L, logs; set (a) / union with verified (b))
Union (237 R, 36 L communes; 272 with covariates): log population -0.36; log operating receipts 2021 -0.48; log personnel spending 2021 -0.47; log 2019-2021 electricity spending per inhabitant (account 60612, principal budget, mean of years present, missing rows not zero) -0.27; lighting-competence membership (BANATIC competence 1030) -0.04; log headcount band -0.49. Maximum 0.49 (raw units: 0.34). Set (a) alone: max 0.53 (receipts -0.53, headcount -0.53, personnel -0.51, population -0.41, electricity -0.27, lighting 0.05 in magnitude). Verified (b) alone: 10 R communes and 0 L, not computable. R communes are smaller than L communes on every size measure. Caveats: headcount band is the 2024 Sirene band, not 2021 (no earlier band in the file); 36 L communes make the differences noisy; these are differences in means, not tests.

## 5. Attrition (usable contract date = linked to an award in set (a) or verified (b) with a computable end date; 34,965 communes of the OFGL 2021 file)
| band (2024 Sirene) | communes | usable | share | assigned to R or L |
|---|---|---|---|---|
| 0-2 employees | 4,780 | 2 | 0.04% | 0 |
| 3-5 | 9,967 | 18 | 0.18% | 2 |
| 6-9 | 5,155 | 17 | 0.33% | 3 |
| 10-19 | 5,661 | 38 | 0.67% | 6 |
| 20-49 | 4,858 | 144 | 3.0% | 37 |
| 50-99 | 1,881 | 165 | 8.8% | 39 |
| 100 or more | 2,371 | 616 | 26.0% | 185 |
| non-employer / missing | 292 | 1 | 0.3% | 0 |
| all | 34,965 | 1,001 | 2.9% | 272 (0.8%) |
(1,004 communes in the union have a computable end; 1,001 of them are in the OFGL 2021 file.)
Coverage rises steeply with size, so any cohort sample is a sample of large communes (NOT a design that can compare communes of the same size across the whole size range).

## 6. Stop rules
1. Each cohort at least 30 independent buyers and 1,000 communes (set (a) + verified (b)): R 231 buyers / 237 communes; L 36 buyers / 36 communes. FAIL (communes 237 and 36 against 1,000; buyers pass in both). The flagged territory set (4,314 R communes from 14 syndicates, 0 L) is not counted.
2. Unit price for at least half the awards, notified-2022 median at least 1.5 times the 2020-21 median, F above 20: share 0.16% (plan population); ratio and F not computable (0 awards with price in the base window). FAIL.
3. No pre-2022 covariate difference above 0.2 SD after region FE: maximum |0.49| (union, logs), 0.34 in raw units. FAIL.
4. Fixed-price share of the locked cohort at least two thirds: 58 locking awards; text rule 0 fixed, 1 indexed, 57 unclear (not decidable, below 30 classified); structured DECP field 23 fixed, 29 indexed (fixed share 44%; with 4 "actualisable" counted as fixed, 47% of 57). FAIL on either measure.
All four fail; design closed on the pre-written rules. No recommendation beyond that is made here.

## Caveats
- DECP covers contracts above EUR 40,000 that were published; below-threshold direct purchases and group purchases through syndicates are not in the cohort sets. Notification date is not supply start; 133 direct-commune rows last 1 month (bridging contracts), which place communes in R.
- Frameworks with annual subsequent contracts produce "conflict" communes; the L cohort needs a duration, which 30% of rows lack.
- The Sirene ODS mirror and the TED API were used as public sources (no login); notice pages on ted.europa.eu answer with a WAF challenge (HTTP 202, `x-amzn-waf-action: challenge`) and were not retried.
