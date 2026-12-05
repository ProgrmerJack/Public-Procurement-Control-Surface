# R51 design phase (outcome masked): realised electricity price = account 60612 / metered MWh (run 2026-12-05)

Script `scripts/revival/r51_design_phase.py` (`python3 -I ...`, about 30 s). Results `results/revival/r51_design_phase.json`. Data and documentation: `/home/user/zdata/fr_lighting/metered/` (SOURCES.md there). Plan: `results/revival/R51_REALISED_PRICE_DESIGN_PHASE.md`.
Labels: FILE = computed by the script from a file on disk; OPENED = I read the document text (PDF converted with pdftotext, or dataset page/metadata JSON); SEARCH = search summary only; NOT VERIFIED = inference or not checked.

## Mask and deviations
- Only one item came from the Cerema file: the boolean `classifiable` (class != "HT"). The script does NOT call r49's loader, because that loader keeps radiance 2014-2021 and pre-2022 switch-off dates in memory; mine reads only `code_insee` and `changes_ep` of each record and drops the rest (json.load parses the whole file, so all fields exist in memory transiently; none is read, kept, printed or saved). Check that my flag equals r49's (FILE): band 6-9 HT 1,833 and band 10-19 HT 1,109 (same as the r49 notes), frame classifiable 3,312 and 4,507 (same). 34,863 of 34,965 OFGL communes are in the Cerema file; 22,765 are classifiable (12,102 HT in the file).
- `r49b_street_light_estimate.json` not opened. No radiance, date or class letter is stored in the JSON.
- `FAILURES.md`: I searched it for the 2026-12-05 entry on account-row coverage differing by band and year and did not find that text (grep for "60612", "absent", "coverage"); I followed the instruction anyway: absent 60612 rows are never set to zero (unlike the r49 script). A price exists only where the main-budget 60612 row exists and is positive AND the metered value exists and is positive.
- Headcount band = Sirene 2024 legal-unit band (as in r49; not 2021). Bands: 0-5 = non-employer, 0, 1-2, 3-5 (15,038 communes); 6-9 (5,155); 10-19 (5,661); 20-49 (4,858); 50+ (4,252); 1 commune without band.

## 1. Metered data: what NAF 84 contains
Sources used (OPENED/FILE): Agence ORE dataset (all grid operators; file 3,123,759 electricity rows, 113 operators, 2011-2025) and Enedis dataset (Enedis network only, 3,763,258 rows, 2011-2025). Both downloaded in full (SOURCES.md). Years covered: 2011-2025 in both files; NAF 2-digit detail only from 2018 (FILE: first year with NAF2 values in ORE is 2018, last 2025). The ORE page text says "2011-2024", the file contains 2025 (FILE). 2011-2017 have no NAF2 and the sector split is coarse (ORE note: RES PRO before 2018).

Who is in NAF 84 (OPENED, ORE methodology note v1.8, 13/08/2024, table of variables): "Code NAF ... sur les 2 premiers caractères (libellé NAF niveau 2, NAF2) uniquement pour les consommations des entreprises (ENT) avec 89 modalités possibles (88 divisions du Code NAF et une modalité « vide » si le code NAF du PDL (Point De Livraison) est inconnu)". Category definitions (ORE dataset schema, OPENED): "ENT: correspond aux consommation des entreprises (clients non résidentiels avec une puissance souscrite >36 kva )"; "PRO: correspond aux consommation des petits professionnels (clients non résidentiels avec une puissance souscrite <=36 kva )". Enedis description (OPENED): "Catégorie des Entreprises ... sites de consommation professionnels raccordés au réseau Enedis en basse tension (BT) dont la puissance souscrite est > 36 kVA ou raccordés en HTA"; "Si pour un site Entreprise donné, Enedis ne dispose pas de l'information code NAF, alors on lui attribue le secteur « Autres »". NAF 84 maps to the tertiary sector (ORE note section 5 and SDES note: "Tertiaire : ... 82, 84, 85, ...").
Where public lighting goes (OPENED, SDES methodological note, Sept 2022, electricity 2018-2021): "les points de livraison correspondant à des dispositifs de comptage d'une puissance inférieure ou égale à 36 kVA auxquels sont associés un code NAF ou un SIRET ou pour lesquels les clients se sont déclarés auprès du fournisseur comme « professionnels » ou « éclairage public et assimilés » relèvent de la catégorie des petits professionnels" (the PDF extraction shows the guillemets as "N ... O"; restored here). And: "Les consommations annuelles et les points de livraison de la catégorie des petits professionnels sont ventilés en 4 secteurs : agriculture, industrie, tertiaire et non affecté. Les consommations annuelles et les points de livraison de la catégorie des entreprises sont ventilés selon le code NAF à 2 positions ...".
FILE confirmation: NAF2 is filled only for category ENT (2021: 169,327 ENT rows; none for PRO or RES); NAF 84 has 109,126 ENT rows and 17 PRO rows (all 2025) over 2018-2025; all NAF 84 rows are grand secteur TERTIAIRE.
Reading (my inference from the quotes, NOT VERIFIED beyond them): NAF 84 holds only supply points above 36 kVA (or HTA) whose holder has a NAF code 84. Public lighting declared as "éclairage public et assimilés" at 36 kVA or less is in category PRO, which has no NAF split, only the four sectors (tertiaire, industrie, agriculture, non affecté/inconnu). No document says that a lighting supply above 36 kVA is coded NAF 84, nor which NAF the communes' lighting points carry. So NAF 84 contains only the large (above 36 kVA) municipal and other public-administration points, and most street lighting is documented as outside it.

Secrecy rule (OPENED): ORE note section 4: "Pour les consommations d'électricité du secteur résidentiel et des petits professionnels, un agrégat est dit secrétisé lorsque le nombre de points de livraison de l'agrégat est inférieur à dix." SDES note (small professionals, electricity): no aggregate is published "si le nombre de points de livraison est inférieur à 10 et la consommation inférieure ou égale à 50 MWh". Enedis: "Les agrégats de données des sites résidentiels sont affichés si le nombre de sites actifs est supérieur ou égal à 10. Les agrégats de données des sites petits Professionnels sont affichés si le nombre de sites actifs est supérieur ou égal à 10 ou si la consommation annuelle de l'agrégat est strictement supérieure à 50 MWh." and "Le secret induit est également protégé : les agrégats sont masqués si leur diffusion permet par recoupement de retrouver des données de sites secrétisés." No rule is stated for category ENT in any of the three documents I read. ORE field note: "Les données secrétisées sont mises à 0"; Enedis: "il n'y a aucune valeur dans les champs nombre de sites et consommation". FILE: in both files masked small-professional rows are blank (not 0); ENT rows are never blank: in ORE 2021 the ENT rows have 0 blank values, and NAF 84 rows published with a single site are common (2021: median 2 sites, 88% of NAF 84 rows have fewer than 10 sites). Hence NAF 84 is not masked by the 10-site rule in practice (secret induit cannot be seen).
Operators (OPENED + FILE): ORE: "Gestionnaires de réseaux de distribution et transport d'électricité et de gaz" (Producteur). From 2018: Enedis commune open data for the Enedis perimeter plus SDES data for all other distributors (ORE note section 2.2.2, table). Enedis dataset: "compteurs raccordés au réseau Enedis". FILE: ORE NAF 84 2021 has 13,853 rows, Enedis 12,978 of them, 54 other operators (local distributors, EDF-SEI, SRD, GEREDIS, SICAE...), 5.5% of NAF 84 MWh outside Enedis. Enedis export NAF 84 totals equal the ORE "Enedis" rows 2018-2025 (e.g. 2021: 10,827,653 MWh in both). I used the ORE file (all distributors) for everything below.

Coverage (FILE; denominator = 34,965 OFGL communes of 2021; "non-masked" = row exists and consumption > 0; rows with blank or zero consumption: 0 to 2 per year, so masking is not the issue; the issue is absent rows, which can mean no such site or an unclassified NAF and cannot be told apart, NOT VERIFIED):
| year | communes with NAF 84 value | no NAF 84 row |
|---|---|---|
| 2018 | 12,809 | 22,156 |
| 2019 | 13,029 | 21,936 |
| 2020 | 13,525 (1 blank/zero) | 21,439 |
| 2021 | 13,813 | 21,152 |
| 2022 | 13,908 | 21,057 |
| 2023 | 14,033 (2 blank/zero) | 20,930 |
(ORE rows 2024: 13,988; 2025: 13,863.) These are communes matched on the 2021 INSEE code.
Share of communes with a non-masked NAF 84 value, by headcount band:
| band (communes) | 2019 | 2020 | 2021 |
|---|---|---|---|
| 0-5 (15,038) | 8.5% | 8.7% | 9.0% |
| 6-9 (5,155) | 24.9% | 25.5% | 26.3% |
| 10-19 (5,661) | 48.2% | 50.6% | 52.0% |
| 20-49 (4,858) | 77.1% | 80.7% | 82.4% |
| 50+ (4,252) | 94.0% | 96.8% | 97.6% |
| all | 37.3% | 38.7% | 39.5% |
Median NAF 84 kWh per inhabitant (communes with a value; population = OFGL ptot of the year; N in JSON):
| band | 2019 | 2020 | 2021 |
|---|---|---|---|
| 0-5 | 105.4 | 80.2 | 87.2 |
| 6-9 | 80.1 | 65.2 | 74.9 |
| 10-19 | 68.1 | 57.6 | 66.0 |
| 20-49 | 69.3 | 59.0 | 66.4 |
| 50+ | 117.0 | 102.2 | 112.6 |
| all | 86.8 | 73.6 | 82.0 |
Verdict on NAF 84: not mostly masked, but present for only 9% of the smallest communes and 26% of the 6-9 band, documented as excluding the small-professional supply points where declared lighting sits. I therefore also ran the alternative below. Choice made before looking at any price: the aggregate named in the task ("tertiaire"), all rows of grand secteur TERTIAIRE in ORE (ENT every NAF, PRO tertiaire, ENT_PRO tertiaire), summed over operators; a commune-year is usable only if every such row is non-blank and positive (blank PRO rows are masked: 6,489 of 34,805 PRO tertiaire rows in 2021). This alternative contains the PRO lighting points but also all private shops, offices and services, so it is labelled "ALT tertiaire" and is expected to understate the price.
ALT tertiaire coverage: communes with usable value 25,994 (2019), 27,759 (2020), 28,233 (2021); share by band 2021: 58.6% (0-5), 93.4%, 98.0%, 99.4%, 99.3%; median kWh/inhabitant 2021: 495, 469, 597, 883, 1,637 by band (2019: 453, 425, 530, 812, 1,567). Row-present but masked communes: 6,486 in 2021.

## 2. Realised price 2019-2023 (FILE)
P = principal-budget account 60612 net debit (obnetdeb - obnetcre, DGFiP balances) / MWh, only where the 60612 row exists and the metered value exists and both are positive. Spending coverage (principal row; absent rows not zero) differs by band and year: 2021: 68.0% (0-5), 82.1%, 96.3%, 99.7%, 99.9%; 2022: 59.9%, 72.0%, 84.5%, 87.5%, 97.3% (27,417 file rows only); 2023: 90.2%, 94.4%, 98.6%, 99.7%, 99.9%. Annex-budget 60612 exists for few communes: positive in 1,329 communes in 2021 (0.3% of band 0-5 to 15.8% of 50+); 1,130 of those are in the NAF 84 price sample in 2021 (1,058 in 2019, 1,115 in 2020, 1,048 in 2022, 1,118 in 2023). Annex spending is NOT added to the numerator.
NAF 84 price (EUR/MWh):
| year | N | median | Q1 | Q3 | IQR/median | share in 50-600 | N in 50-600 | median within 50-600 |
|---|---|---|---|---|---|---|---|---|
| 2019 | 12,446 | 360.8 | 199.7 | 645.6 | 1.24 | 68.1% | 8,478 | 282.2 |
| 2020 | 12,925 | 410.3 | 223.1 | 770.9 | 1.34 | 62.9% | 8,125 | 296.2 |
| 2021 | 13,177 | 380.9 | 209.9 | 702.2 | 1.29 | 65.6% | 8,643 | 286.1 |
| 2022 | 12,013 | 441.8 | 243.1 | 791.4 | 1.24 | 60.9% | 7,316 | 312.2 |
| 2023 | 13,808 | 564.3 | 296.5 | 1,007.6 | 1.26 | 49.3% | 6,804 | 327.2 |
By band (2021 median, N): 0-5 399.6 (1,012); 6-9 415.4 (1,171); 10-19 457.9 (2,854); 20-49 438.1 (3,993); 50+ 300.4 (4,146).
ALT tertiaire price: 2021 N 24,618, median 38.1, Q1 19.5, Q3 70.0, IQR/median 1.32, share in 50-600 38.9% (N 9,571); 2019 median 40.6, 2020 38.6, 2022 41.7, 2023 52.1; within 50-600 the 2021 median is 81.5. By band 2021 the median falls with size (53.6 for 0-5 to 20.2 for 50+).
Comparison with the regulated "Bleu" tariff (CRE deliberation 2021-08 of 14 Jan 2021, OPENED, saved PDF): "la CRE propose une évolution du niveau moyen des TRVE de +2,17 % HT (soit 2,71 €/MWh ...) : + 1,93 % HT soit + 2,42 €/MWh ou + 1,61 % TTC, pour les tarifs bleus résidentiels ; + 3,23 % HT soit + 4,02 €/MWh ou + 2,61 % TTC, pour les tarifs bleus professionnels"; and "le niveau moyen des tarifs résidentiels et professionnels, qui pour 2021 vaut respectivement 127,84 €/MWh HT pour les résidentiels et 128,25 €/MWh HT pour les non-résidentiels". So 2021 average Bleu level: 128.25 EUR/MWh HT (non-residential); implied level before the 1 Feb 2021 change about 124.2 (128.25 minus 4.02; my arithmetic, applies to 2020). 2019 level: NOT VERIFIED (a search summary only mentions +7.7% on 1 June 2019: SEARCH). Whether the 60612 amounts are HT or TTC, and whether 128.25 includes network charges as a delivered price, is NOT VERIFIED (I read "HT" as before VAT and taxes only by the document's own wording). The NAF 84 2021 median (381) is about 3.0 times the Bleu average and above the plan's 100-250 band; the within-range median (286) is 2.2 times it. Reason (inference, NOT VERIFIED): the numerator covers all supply points of the commune while the denominator holds only those above 36 kVA, so the ratio overstates the unit price in communes where most consumption is below 36 kVA. The ALT median (38) is a third of the Bleu level because its denominator also holds private tertiary use.

## 3. Exposure (FILE; main exposure = log P(t) - log P(2021), both years P in 50-600)
| | 2021 to 2022 | 2021 to 2023 |
|---|---|---|
| N (classifiable) | 6,629 (6,031) | 5,808 (5,282) |
| mean dlogP | 0.129 | 0.295 |
| SD | 0.356 | 0.450 (classifiable 0.454) |
| p1 / p5 / p10 / p25 | -0.918 / -0.425 / -0.244 / -0.041 | -1.135 / -0.448 / -0.232 / 0.056 |
| p50 / p75 / p90 / p95 / p99 | 0.127 / 0.304 / 0.513 / 0.672 / 1.161 | 0.325 / 0.569 / 0.799 / 0.941 / 1.361 |
| départements with any / >= 30 usable communes | 100 / 86 (classifiable 78) | 100 / 80 (classifiable 73) |
| variance share between départements (SS between / SS total) | 9.2% (adjusted for group count 7.8%) | 14.1% (adjusted 12.6%; classifiable 14.9% / 13.3%) |
Mean dlogP by band, 2021 to 2023 (N, mean, SD): 0-5 344, 0.145, 0.422; 6-9 439, 0.205, 0.467; 10-19 1,041, 0.228, 0.452; 20-49 1,548, 0.258, 0.472; 50+ 2,435, 0.385, 0.418. (2021 to 2022: 0.069, 0.100, 0.109, 0.123, 0.152.) The mean rises with commune size; the plan's size test is within band x département (next line).
Within band-by-département cells (cells with at least 2 communes; outcome and covariate each de-meaned by cell; 2021 to 2023: 5,778 communes in 414 cells): correlation of dlogP with log 2021 population 0.081, log 2021 operating receipts (OFGL consolidated) 0.067, log 2021 personnel spending 0.065. 2021 to 2022 (6,603 communes, 413 cells): 0.058, 0.047, 0.045.
ALT tertiaire (labelled): N 8,525 (classifiable 5,849) for 2021-2023, SD 0.347, mean 0.255, between-département 9.5%, 82 départements with >= 30 (63 classifiable), within-cell correlations 0.034, 0.013, 0.021.

## 4. Division bias (FILE; same samples)
NAF 84, 2021 to 2023: corr(dlogP, dlogQ) = -0.621 (2021 to 2022: -0.730); SD of dlogQ 0.328, of dlogS 0.356; corr(dlogP, dlog spending) 0.691 (0.594). Fixed-quantity exposure: quantity set to the mean of the usable 2019, 2020 and 2021 quantities (needs all three), so the price change is the change in log spending (the fixed quantity cancels in logs): N 5,438; corr with the main exposure 0.697 (2021 to 2022: 0.594, N 6,244); classifiable 0.706. In levels (EUR/MWh change at fixed quantity vs change in P): 0.591 (0.559); fixed-quantity level change vs main dlogP 0.515 (0.475). Mean of the fixed-quantity log exposure 0.255 vs 0.306 for the main exposure on the same sample.
ALT tertiaire: corr(dlogP, dlogQ) -0.524 (2021-2023), -0.537 (2021-2022); fixed-quantity corr with main 0.751 / 0.752.
Reading: dlogP and dlogQ are strongly negatively related (by construction when the quantity is noisy, or if spending is rigid, or if consumption falls when prices rise: not separable here, NOT VERIFIED).

## 5. Stop rules (judged on NAF 84, the plan's measure; ALT shown beside; no rule changed)
Interpretation choices fixed before judging: rule 1 "in each of 2019-2021 and 2023" is shown in two readings; rule 2 on all communes with a positive price (untrimmed), in-range figures shown beside; rules 2-4 judged on all usable communes, classifiable-only shown beside; rules 3 and 4 judged on the 2021-to-2023 exposure.
1. At least 5,000 classifiable communes with a price in EUR 50-600 in each of 2019-2021 and 2023. NAF 84: per-year counts 7,595 / 7,303 / 7,782 / 6,061 (each above 5,000); the same classifiable communes in all four years: 4,571 (all communes: 4,981). **FAIL** (passes on the per-year reading, fails on the all-four-years reading; I record FAIL because a panel of the same communes is what the exposure needs). ALT: 6,816 / 6,623 / 6,513 / 9,562 per year; 4,604 in all four; FAIL on the same basis.
2. 2021 median between EUR 100 and 250 and IQR at most half the median. NAF 84: median 380.9, IQR 492.2 = 1.29 x median (within-range: median 286.1, IQR/median 0.80; classifiable only: 375.1, 1.29). **FAIL** (both conditions). ALT: median 38.1, IQR/median 1.32; FAIL.
3. SD of dlogP 2021 to 2023 at least 0.25 and at least 60 départements with 30 or more usable communes. NAF 84: SD 0.450 (classifiable 0.454); 80 départements (classifiable 73). **PASS**. ALT: 0.347, 82 (63); PASS.
4. Within band and département |corr| of dlogP with 2021 population, receipts, personnel spending at most 0.2, and fixed-quantity exposure correlates with the main one at 0.6 or more. NAF 84: 0.081 / 0.067 / 0.065; fixed-quantity correlation 0.697. **PASS**. ALT: 0.034 / 0.013 / 0.021; 0.751; PASS.
Result: rules 1 and 2 FAIL, rules 3 and 4 PASS (NAF 84 and ALT alike). All four must hold, so the stop rules are not met. No recommendation.

## Caveats
- The price level is not a unit price: spending in the main budget covers every supply point (buildings and lighting, any power), the NAF 84 denominator only those above 36 kVA with NAF 84, the ALT denominator includes private tertiary use. Level and change both mix numerator and denominator coverage; changes in the share of consumption above 36 kVA would move P.
- Absent NAF rows are ambiguous (no site, no NAF code, or merged commune code); the sample is selected on having an above-36 kVA public-administration site, which is strongly size dependent (9% of band 0-5, 98% of 50+).
- Spending rows 2022 are missing for many communes (27,417 rows vs 30,635 in 2021 and 34,777 in 2023); the 2022 and 2023 account files use M57 for many communes (nomenclature column), and whether 60612 is comparable across M14 and M57 is NOT VERIFIED.
- Matching is on the 2021 INSEE code (ORE re-codes to the latest commune list; DGFiP by SIREN); communes whose code changed may be lost (Enedis and ORE differ by 7 to 67 communes per year in NAF 84 row counts).
- Band is the 2024 Sirene band. Within-cell correlations de-mean by band x département cells of at least two communes; the sample for rule 4 is those cells only.
- The 128.25 EUR/MWh CRE figure is a tariff average for 2021 only; 2019 and 2020 levels were not opened.
- Metadata of ORE says the field nombre_de_mailles_secretisees is a thermosensitivity percentage (OPENED in the schema JSON), which contradicts the methodology note; not used.
