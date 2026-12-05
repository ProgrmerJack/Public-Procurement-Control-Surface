# R53 gate: street-light switch-off and night-time injury accidents (run 2026-12-05)

Plan: `results/revival/R53_SWITCH_OFF_ROAD_SAFETY_PLAN.md` (bars unchanged). Script: `scripts/revival/r53_switch_off_safety_gate.py`; numbers: `results/revival/r53_switch_off_safety_gate.json`. Data: `/home/user/zdata/fr_accidents/` (SOURCES.md there).
Labels: FILE = computed from files on disk in this run; OPENED = I read the document (WebFetch returns a model-written summary, marked "summary"; the ministerial answer was read in full text with pdftotext); SEARCH = search-result summary only; NOT VERIFIED = my inference.

## 0. Rule kept
Accident-level records come from one function, `load_year_filtered`, which keeps a record only if its date is before its commune's cutoff (pre-2022 group: first day of the month of the detected date; 2022-2023 group and never group: 2022-01-01; all others: not returned), before any aggregation, with assertions (including "date < own detected date" for the pre-2022 group). Years 2022-2024 are never loaded at accident level. The only unsplit tabulation is national totals by year and hour band (no commune key). Exploratory disclosure: while checking file formats I printed, for seven named communes (the five tested below plus Havange and Héming, chosen from rows I had seen), national accident counts for 2014-2018 versus 2019-2024; I had not looked up their switch-off dates. No other accident count dated after a switch-off date was printed.

## 1. Data source (task 1)
- data.gouv.fr: one plain attempt, `curl: (35) Recv failure: Connection reset by peer`; not retried (FILE).
- Obtained instead (FILE): OpenDataSoft public hub, dataset `accidents-corporels-de-la-circulation-millesime`, publisher "Ministère de l'Intérieur", modified 2026-09-11 per its metadata, years 2012-2024; I took 2014-2024, 11 files, one row per accident, 18 fields. It is a derived joined mirror, not the raw caracteristiques/usagers tables. `grav` and `catu` are lists per accident (one entry per user): killed-or-hospitalised victims are counted as entries "Tué" or "Blessé hospitalisé". Not verified against ONISR totals.
- INSEE COG 2025 (insee.fr files) for the code geography and merger table. Cerema's 34,875 codes all exist in COG 2025.
- Person step if the raw files are wanted: data.gouv.fr dataset "bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2024" in a browser (file names not verified).

## 2. Data quality (task 2; national, all years)
Commune code rule (documented in script `build_code`): from 2019, `com` is the 5-character INSEE code. Up to 2018, `dep` is 2 characters (Corsica '201'/'202', overseas '971'-'976') and `com` the 3-character local code: metropolitan = dep+com; Corsica = '2A'/'2B'+com; overseas = '97'+dep[2]+last two characters of com (`com` for 974 reads '016' in 2014 and '416' in 2018). The mirror's own `insee` field agrees with this rule everywhere except Corsica before 2019 (where it is wrong). Then: code in COG 2025 communes -> itself; arrondissement / commune déléguée or associée -> parent (COMPARENT); old code in INSEE movement table (MOD 31, 32, 33, 41, 50, from 2000, 1,955 rules) -> new commune; overseas-collectivity code (COMER list) -> usable but outside the frame; else unusable.
Tests (all PASS, FILE): Paris 20 arrondissement codes 75101-75120 seen in both formats, all resolve to 75056; Lyon 69381-69389 in both formats -> 69123; Marseille 13201-13216 in both formats, and commune-level 13055 (the form used before 2019 for most Marseille records) -> 13055. Five small communes chosen before testing: Bouillante 97106 (Guadeloupe), Peypin 13073, Limonest 69116, Luzillé 37141, Saint-Jouvent 87152: each appears before and from 2019, the code built from raw fields equals the COG code, and every row carrying the commune's name (police name or mirror name) maps to that code, in both formats. (Names used only for the test.)

| Year | accidents | hour usable | commune usable | both | built-up 0-5 h | shoulder | evening | day |
|---|---|---|---|---|---|---|---|---|
| 2014 | 59,854 | 100% | 99.98% | 99.98% | 2,301 | 2,170 | 9,447 | 27,154 |
| 2015 | 58,654 | 100% | 100% | 100% | 2,239 | 2,121 | 8,739 | 25,320 |
| 2016 | 59,432 | 100% | 99.99% | 99.99% | 2,275 | 2,224 | 8,792 | 25,017 |
| 2017 | 60,701 | 100% | 100% | 100% | 2,228 | 2,307 | 8,895 | 25,033 |
| 2018 | 57,783 | 100% | 100% | 100% | 2,182 | 2,234 | 8,582 | 24,062 |
| 2019 | 58,840 | 100% | 99.99% | 99.99% | 2,371 | 2,325 | 8,577 | 24,731 |
| 2020 | 47,744 | 100% | 100% | 100% | 1,912 | 1,747 | 7,166 | 19,960 |
| 2021 | 56,518 | 100% | 100% | 100% | 1,928 | 1,950 | 8,115 | 24,324 |
| 2022 | 55,302 | 100% | 100% | 100% | 2,272 | 2,129 | 8,051 | 22,584 |
| 2023 | 54,822 | 100% | 100% | 100% | 2,264 | 2,039 | 8,033 | 21,990 |
| 2024 | 54,402 | 100% | 100% | 100% | 2,268 | 2,131 | 7,800 | 21,811 |

Bands: 0-5 h = 0:00-4:59; shoulder = 22:00-23:59 and 5:00-5:59; evening = 18:00-21:59; day = 6:00-17:59. Built-up = `agg` "En agglomération". Hour usable = parses as HH:MM within range. Minimum over years of the joint share: 99.985% (bar 95%). Caveat: "00:00" is 0.15-0.19% of records from 2019 and 0% before (the mirror shows no 00:00 before 2019); excluding it the joint minimum is 99.81%. Routes by year are in the JSON (e.g. 2014: 51,791 direct, 7,408 arrondissement, 522 delegated/associated, 124 via merger table, 9 unresolved; from 2019 about 440-550 overseas-collectivity codes per year).

## 3. Frame (task 3; FILE)
Cerema file (34,875 communes). Detected date = first date of `d_extinct` (YYYY-MM). Groups: unclassifiable (class HT) 12,102; **pre-2022 6,022**; **2022-2023 6,153** (2022: 4,077; 2023: 2,076); 2024-2025 364 (not used); **never 10,234** (classes X 7,248, R 2,396, D 554, DR 36; includes Paris, Lyon, Marseille, class R). Never = no total-switch-off date; it can include partial switch-offs (class R) and extensions (class D).
Built-up injury accidents, 2014-2021, communes with at least one: 2022-2023 group 3,565 communes (914 with a 0-5 h accident); never group 4,751 (1,278); pre-2022 group (before own date only) 343 communes with a 0-5 h accident.

| Group | 0-5 h | shoulder | evening | day |
|---|---|---|---|---|
| 2022-2023, 2014-2021 | 2,169 | 2,189 | 10,270 | 31,345 |
| never, 2014-2021 | 13,702 | 13,450 | 51,852 | 145,274 |
| pre-2022, before own date | 679 | 646 | 2,900 | 8,775 |

By year (0-5 h / shoulder / evening / day) 2022-2023 group: 2014 303/279/1453/4352; 2015 267/271/1304/3873; 2016 208/265/1278/3710; 2017 273/286/1347/4141; 2018 304/300/1279/3773; 2019 299/281/1285/3911; 2020 247/237/1054/3296; 2021 268/270/1270/4289. Never group: 2014 1816/1717/7165/20213; 2015 1789/1662/6643/19106; 2016 1884/1773/6737/18989; 2017 1760/1833/6770/18537; 2018 1685/1764/6537/18044; 2019 1846/1843/6462/18200; 2020 1449/1352/5437/14545; 2021 1473/1506/6101/17640. Pre-2022 group by year is in the JSON (it shrinks by construction: 2014 138 night, 2021 9).

## 4. Lighting-condition field (task 4; 0-5 h built-up, 2014-2021)
| Group | n | night, no public lighting | night, lighting not lit | night, lighting lit | day or dusk |
|---|---|---|---|---|---|
| 2022-2023 | 2,169 | 299 (13.8%) | 81 (3.7%) | 1,769 (81.6%) | 20 (0.9%) |
| never | 13,702 | 998 (7.3%) | 380 (2.8%) | 12,217 (89.2%) | 107 (0.8%) |
Per-year counts in the JSON. The 2022-2023 group already has a higher share "no public lighting" before any switch-off.

## 5. Placebo (task 5; FILE)
Panel: 6,153 communes (2022-2023 group, fake date = detected date minus 48 months, 2018-01..2019-12) and 10,234 never communes; 2014-2021, 32 quarters, bands 0-5 h / evening / day (shoulder excluded); commune-by-band and band-by-quarter effects; exposure = share of the quarter's months on/after the fake month, in the treated band, in the 2022-2023 group. Poisson pseudo-likelihood (pyfixest `fepois`, CRV1 by département, 101 clusters); my own block-coordinate solver reproduces the coefficient to 1e-5 and is used for permutations. Permutation: 500 permutations of the fake dates across the 6,153 communes, seed 45 (the plan's randomisation).

| Outcome (treated band) | Coef (log pts) | SE (dép.) | Clustered 95% | Permuted dates: p2.5, p97.5 | half-width | mean of permutations | inside |
|---|---|---|---|---|---|---|---|
| Accidents, 0-5 h | +0.151 | 0.080 | -0.006, +0.308 | 0.105, 0.165 | **0.030** | +0.136 | yes |
| Accidents, evening as pseudo-treated (comparison 0-5 h and day) | +0.012 | 0.064 | -0.114, +0.137 | 0.001, 0.036 | 0.017 | +0.019 | yes |
| Killed or hospitalised victims, 0-5 h | +0.131 | 0.061 | +0.011, +0.250 | 0.067, 0.154 | 0.043 | +0.110 | yes |
Evening pseudo-treated with day only as comparison: +0.012, SE 0.064 (no randomisation).
Reading: the date-permutation interval is centred on +0.136, not 0, and its width (SD 0.015) is five times smaller than the clustered SE (0.080). It randomises only the timing of the fake date within the group, so the persistent difference between the 2022-2023 group and the never group in how the 0-5 h band moved over 2014-2021 stays in every draw. Descriptive support (FILE): 0-5 h share of (0-5 h, evening, day) built-up accidents in the 2022-2023 group, 2014-2021: 4.96, 4.90, 4.00, 4.74, 5.68, 5.44, 5.37, 4.60%; never group: 6.22, 6.50, 6.82, 6.50, 6.42, 6.96, 6.76, 5.84%.
Supplementary (not a gate bar, added after seeing the above): permuting the group labels with their fake dates across all 16,387 communes (500 draws, seed 45 stream) gives a null centred near zero: accidents 0-5 h interval -0.173 to +0.168, half-width 0.170 (SD 0.102), estimate inside; evening interval -0.093 to +0.100 (half-width 0.097); killed-or-hospitalised -0.117 to +0.130 (half-width 0.123), estimate +0.131 just outside (rand. p 0.04).
Caveats: the hospitalised definition changed in 2018 (mirror counts of "Blessé hospitalisé" fall from 23,269 victims in 2014 to 19,653 in 2018 in the files I looked at); the 2022-2023 group has only 2,169 night accidents; the group definition uses Cerema's post-2021 dates (commune-level, allowed); never includes partial changes; Paris, Lyon and Marseille are in the never group.

## 6. Prior work (task 6; four searches, French and English; only what was opened)
1. Steinbach, Perkins, Tompson et al., J Epidemiol Community Health 2015 (PMC4680141, OPENED via WebFetch summary): 62 of 174 local authorities in England and Wales; collisions from STATS19 2000-2013 by road segment; lighting changes supplied by authorities; controlled interrupted time series, conditional Poisson, daytime collisions as control, pooled by region. Night collisions rate ratio: switch-off 0.97 (0.82-1.15), part-night 0.95 (0.84-1.07), dimming 1.00 (0.91-1.10), white light 1.01 (0.93-1.09); serious or fatal: no association. Not France, dates not satellite-detected.
2. Assemblée nationale written question 12888 and ministry answer (JO 15 Jan 2019 p. 402; OPENED, pdftotext): "aucun bilan sécuritaire n'existe"; states about 12,000 communes had partial or total mid-night switch-off in Nov 2017 "sans augmentation constatée des accidents ou des délits routiers"; no data or method. Not a study.
3. Beaudet research page (OPENED via WebFetch summary): crime paper (municipality-year, staggered DiD, a national database of switch-offs, 2017-2023) and VIIRS detection paper; no road-accident paper listed.
4. SEARCH only, not opened: Cerema pedestrian-accident fact sheet using BAAC 2010-2014 (descriptive); Braine-l'Alleud (Belgium) local police statement after a one-month midnight-5 h switch-off; Cerema 2024-2026 mapping pages (see street-lighting notes). Searches for other countries returned only the Steinbach study.
Result: nothing opened publishes road-accident outcomes against satellite-detected switch-off dates at national scale in France. Bound: four searches; a negative result is not proof of absence. The SSRN 7403127 paper (street-light detection) was not opened.

## 7. Gate table
| Bar | Judged on | Result |
|---|---|---|
| Placebo estimate inside its randomisation interval | +0.151 in [0.105, 0.165] | PASS |
| Randomisation half-width <= 0.10 log points, 0-5 h accidents | 0.030 | PASS |
| Commune and hour identified for >= 95% of records every year | minimum 99.985% | PASS |
| Commune code mappable across the 2019 change | Paris/Lyon/Marseille and five-commune tests | PASS |
| Prior work has not published the same national design | nothing found in what I opened | PASS |
Bars are applied as written. Readers should weigh section 5: the pre-specified interval is not centred on zero.

## 8. R53b gate run (2026-12-05; plan section "R53b: redesigned gate" applied as written; bars unchanged)
Script `scripts/revival/r53b_switch_off_safety_gate.py` (imports the first gate's loaders; the first script and JSON are untouched); numbers `results/revival/r53b_switch_off_safety_gate.json`. Labels: FILE. Data rule kept: accident-level records come from one function that filters on each commune's own cutoff before any aggregation (2014-2019 for the treated and comparison communes; for the information-only variant, pre-2022 switchers are cut at the start of the quarter containing their own true detected month), with assertions; years 2020-2024 are not read.

**Sets.** Treated: 6,153 classifiable communes with a detected total switch-off 2022-01..2023-12 (96 départements; all have a 2021 population from OFGL `ptot`). Placebo date = own detected month minus 48 months (2018-01..2019-12). Treated 2021 population: p5 163, p25 487, median 1,085, p75 2,748, p95 10,387, max 175,057, mean 2,887. Comparison: never-switched classifiable communes with 2021 population in [163, 10,386.8] (the treated 5th-95th percentile range): 8,518 communes (100 départements; 4 never-switched communes lack a population and are out); population p5 201, p25 377, median 731, p75 1,580, p95 5,254, max 10,343, mean 1,392. Pooled terciles: cut at 529 and 1,439 (treated 1,706 / 1,911 / 2,536; comparison 3,189 / 2,976 / 2,353).

| Built-up injury accidents 2014-2019 | 0-5 h | evening 18-22 h | day 6-18 h | communes with a 0-5 h accident |
|---|---|---|---|---|
| Treated (6,153) | 1,654 | 7,946 | 23,760 | 752 |
| Comparison (8,518) | 808 | 3,084 | 9,447 | 598 |
Killed-or-hospitalised victims, 0-5 h / evening / day: treated 1,005 / 3,872 / 11,243; comparison 591 / 1,871 / 5,491.
Arithmetic for the later estimate (treated, no post data): 752 of 6,153 communes (12.2%) have at least one 0-5 h accident in 2014-2019; mean 0.0448 accidents per treated commune-year (1,654 / (6,153 x 6)); 0.0272 killed-or-hospitalised victims per commune-year. Per commune with at least one, 0.367 per year.

**Model.** Poisson pseudo-likelihood, commune-by-band effects, band x quarter x population-tercile effects AND band x quarter x département effects (both sets feasible, so the band x year x département fallback was not used), 24 quarters, bands 0-5 h / evening / day (shoulder excluded), built-up only. Exposure: share of the quarter on/after the placebo month, 0-5 h band, treated communes. Own solver (commune effects profiled out by collapsing identical classes) equals pyfixest `fepois` to 1e-9 in all seven fits; SE = pyfixest CRV1 by département (100 clusters). Randomisation: 1,000 draws, seed 45; within each of 286 département x tercile cells (271 with at least one treated commune; 2 cells have every commune treated), the same number of treated communes is re-drawn and the cell's own placebo dates are re-assigned at random to them.

| Outcome (pseudo-treated band) | Coef (log pts) | SE (dép.) | Randomisation p2.5 / p97.5 | centre (midpoint; mean) | half-width | estimate inside |
|---|---|---|---|---|---|---|
| Accidents, 0-5 h (main) | +0.119 | 0.112 | -0.215 / +0.233 | +0.009; +0.010 | 0.224 | yes |
| Accidents, evening pseudo-treated | -0.097 | 0.059 | -0.119 / +0.118 | -0.001; -0.003 | 0.119 | yes (-0.097 vs -0.119) |
| Info: killed or hospitalised, 0-5 h | +0.209 | 0.149 | -0.293 / +0.341 | +0.024; +0.020 | 0.317 | yes |
| Info: killed or hospitalised, evening | -0.069 | 0.078 | -0.174 / +0.135 | -0.019; -0.016 | 0.155 | yes |
| Info: variant (adds 5,487 pre-2022 switchers with fake dates 4 years before own date), accidents 0-5 h | +0.089 | 0.102 | -0.188 / +0.204 | +0.008; +0.005 | 0.196 | yes |
| Info: variant, evening | -0.089 | 0.054 | -0.094 / +0.094 | +0.000; 0.000 | 0.094 | yes (-0.089 vs -0.094) |
| Info: variant, killed or hospitalised, 0-5 h | +0.105 | 0.124 | -0.242 / +0.285 | +0.021; +0.011 | 0.264 | yes |

**Gate bars (as written).**
| Bar | Judged on | Result |
|---|---|---|
| (i) randomisation interval centred within +/-0.03 of zero | midpoint +0.009 | PASS |
| (ii) placebo estimate inside the interval (0-5 h accidents) | +0.119 in [-0.215, +0.233] | PASS |
| (iii) half-width at most 0.10 log points, 0-5 h accidents | 0.224 | FAIL |
| (iv) evening pseudo-treated band inside its own interval | -0.097 in [-0.119, +0.118] | PASS |
Per the plan's last bullet, the half-width bar failing means the limit is the number of night accidents in small communes (1,654 treated and 808 comparison 0-5 h accidents over six years in 14,671 communes) and the direction is closed for these data; the plan allows no further redesign. This note records the result and does not recommend.

**Caveats.** (a) The evening placebo is close to the edge of its interval (-0.097 vs -0.119; -0.089 vs -0.094 in the variant) and its clustered 95% interval for the main run is -0.213 to +0.019. (b) The randomisation half-width (0.224) is close to the clustered 1.96 x SE (0.219), so the two inference routes agree on the width. (c) Variant: pre-2022 communes keep their own data windows; 4,278 of 5,487 have windows shorter than 24 quarters and only 2,741 have both unexposed and exposed quarters; in the permutations they receive dates from the cell's pool regardless of window; terciles keep the main cutpoints. (d) The treated set is not restricted to the comparison's population range (treated max 175,057 against comparison max 10,343); the tercile x département effects absorb the difference in level only. (e) Hospitalised definition change in 2018 (section 5) applies to the information-only victims results. (f) Mirror of the national file, not the raw tables (section 1).
