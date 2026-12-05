# R55 gate: 2022 electric school-bus lottery, downstream outcomes (executed 2026-12-05)

Script `scripts/revival/r55_school_bus_downstream_gate.py`; results `results/revival/r55_school_bus_downstream_gate.json`; crosswalk `/home/user/zdata/school_bus/epa/selectee_id_crosswalk.csv`; outcome files and SOURCES.md under `/home/user/zdata/school_bus/outcomes/`.
Labels: FILE = rows read from a downloaded file. OPENED = page or document text read. SEARCH = search-summary only. NOT VERIFIED = not checked or not reachable.
No winner-versus-loser comparison of any attendance, absenteeism or test-score figure was made. The real winner label is never merged with an outcome column (asserted in `attach_outcome`); the power step draws random labels within state, with the number per state set from counts of winners and applicants (no district IDs, no outcomes). Nothing was merged between winner status and outcome availability either: coverage is reported pooled.

## 1. Winner IDs (FILE: List-of-CSB-Rebate-FY2022-Selectees-Final.pdf, parsed by column geometry; 391 rows, 2,468 buses, $913,132,000, matching the earlier notes)
Matching: state plus normalised name (lower case, punctuation and bracketed codes removed, abbreviations expanded) against NCES CCD LEA directory 2021-22 (19,713 rows) and the 2022 prioritised list (7,676 rows). Tier 1 exact; tier 2 generic words dropped (never needed); fuzzy (difflib, 0.75) used only on rows with no exact hit.
| | Rows |
|---|---|
| Matched unambiguously (exact normalised) | 385 (98.5%), 385 distinct IDs, none shared, none on the 2022 waitlist |
| Ambiguous (two candidate IDs, not assigned) | 5: Lakeside Union Elementary CA; Pleasant Point ME; Chickasaw Co MS (one candidate is a closed LEA); Eastern Local OH; Grove OK |
| Unmatched | 1: Morongo School CA (Morongo Band of Mission Indians; fuzzy best is Morongo Unified at 0.64, rejected on review; WRI lists "Morongo School" with no federal ID) |
Information only, not used to assign: for four of the five ambiguous rows, exactly one candidate has a 2022-round bus count in the adoption dataset equal to the award; for Pleasant Point neither has any.
- Prioritised: 382 matched rows are prioritised (list flag Yes, or price implies prioritised; 369 by the list alone, 13 by price only, 3 matched rows not prioritised). The six unresolved rows are all priced as prioritised. Share matched = 382/388 = 98.45% (bar 95%).
- Fuel by price per bus (Program Guide Tables 2 and 3, bus plus infrastructure): 365 rows electric-only, 14 non-electric (propane or CNG prices, for example Mesa AZ 25 buses at $30,000 each, Toledo OH), 12 mixed or undetermined (electric count range in the CSV). Price check shows 373 prioritised-only, 16 either, 2 non-prioritised-only.
- Entities flagged: charters 10 among matched; state, service or supervisory-union or "office" entities (Hawaii DOE, Puerto Rico DOE, American Samoa DOE, Connecticut Technical Education and Career System, LA County Office of Education, NYC Chancellor's Office, three VT supervisory unions, Henniker SAU, Lower Pioneer Valley collaborative, Kiamichi Tech) and Maine RSUs and Regional SD 01 CT flagged as possibly spanning several districts (column `entity_may_span_several_districts`). Applicant is a vendor for 186 rows; South Carolina Department of Education filed for 16 separate districts; the programme allows one district per application, so no row is a genuine multi-district application on its face (NOT VERIFIED for the CT regional district).
- Matched selectees with no 2022-round bus in the adoption dataset (WRI v10): 59 of 385 (57 of 382 prioritised); 44 are electric-only awards, 14 are non-electric awards (the dataset tracks electric buses), 1 mixed. With no bus delivered or operating: 63. For 13 matched districts the dataset has some 2022-round buses but a different count from the award. EPA reports 56 withdrawals as of 30 Sep 2024 (OPENED earlier).

## 2. Outcome data availability
| Source | URL | Licence | Years | Districts | ID | Downloaded |
|---|---|---|---|---|---|---|
| ED Data Express chronic absenteeism (EDFacts) | https://eddataexpress.ed.gov/resources/reports-and-files/chronic-absenteeism-data | none stated | 2020-21, 2021-22, 2022-23 only (nothing later posted; 2018-19 only via JavaScript tool) | 17,526 / 17,802 / 17,996 LEAs | LEAID | yes |
| SEDA 2025.2 admin-district scores | https://edopportunity.org/trends/data/downloads/ ; doi 10.25740/np279jm6134 | non-commercial, acknowledge | 2009-2019, 2022-2025 (spring year) | 9,516 to 13,487 per year, math and reading | sedaadmin = LEAID | yes |
| AEI Return to Learn | https://returntolearntracker.net/ | permission by contact; none stated | 2016-17 to 2024-25 | over 14,700 | not stated | no bulk file; not contacted |
| Education Recovery Scorecard | https://educationscorecard.org/ | not stated | spring 2022 to 2024 or 2025 (built on SEDA) | about 8,700 in 43 states (SEARCH) | not stated | no download link; SEDA used instead |
State report cards: not downloaded; single-state files cannot cover a 53-state sample.
Applicant sample = 385 matched selectees + 1,546 waitlisted = 1,931 districts (1,310 prioritised; no ID on both lists). Counts with a value (pooled):
- Chronic absenteeism: 2020-21 1,882; 2021-22 1,895; 2022-23 1,902; 2023-24 and 2024-25: no file (0).
- SEDA math: 2019 1,600; 2022 1,438; 2023 1,450; 2024 1,423; 2025 1,264. Reading: 1,643; 1,402; 1,477; 1,447; 1,235.
- Usable (2019, 2022 and the post year all present), share of 1,931: math 2024 70.69%; reading 2024 67.74%; math 2025 62.35%; reading 2025 56.76%. Prioritised only (1,310): math 2024 69.08%.
Deviation: the plan names 2018-19 and 2021-22 as the two pre-years. For chronic absenteeism 2018-19 is not in any file I could download, so the two pre-years used are 2020-21 and 2021-22.

## 3. Power from pre-lottery years (seed 45, 1,000 draws, random labels within state, state fixed effects by demeaning)
Fake winners per state = round(covered districts in state x winner share of applicants in that state), so about 20% overall (29% among prioritised). Half-width = (97.5th minus 2.5th percentile)/2.
| Outcome (pre-change) | Sample | N | SD of change (pooled; within state) | Half-width |
|---|---|---|---|---|
| Chronic absenteeism pp, 2021-22 minus 2020-21 | all | 1,882 | 12.93; 11.38 | 1.314 |
| | prioritised | 1,270 | 13.48; 11.82 | 1.556 |
| Math SD, 2022 minus 2019 (EB) | all | 1,408 | 0.1852; 0.1694 | 0.02274 |
| | prioritised | 943 | 0.1965; 0.1800 | 0.02609 |
| Reading SD, 2022 minus 2019 (EB) | all | 1,351 | 0.1474; 0.1348 | 0.01912 |
| | prioritised | 915 | 0.1578; 0.1449 | 0.02073 |
Robustness (JSON): unshrunk SEDA scores give 0.0243 / 0.0277 (math) and 0.0191 / 0.0221 (reading); chronic absenteeism 2022-23 minus 2021-22 gives 0.916 (all), 0.995 (prioritised) but 2022-23 began before the lottery.

## 4. Benchmark, quoted
- Pedde et al., Nature Sustainability 2023 (attendance): ABSTRACT ONLY (publisher sends to an identity-provider endpoint; no open copy found). Abstract: "Districts randomly selected for funding had greater attendance improvements after the lottery than unselected districts, resulting in over 350,000 estimated additional student days of attendance each year (95% confidence interval = -70,678 to 772,865)". The percentage-point figures come from HEI Research Report 221 (FILE, full text; same analysis): "(0.06 pp; 95% CI: -0.01 to 0.13)" overall; "0.45 pp (0.26 to 0.65)" for pre-1990 buses; highest-ridership group "0.14 pp (-0.05 to 0.32)". HEI: districts averaged 3.6 (SD 2.7) buses requested (selected 3.7); no fleet size, no per-bus or fleet-share scaling reported; ridership proxy = buses requested x 72 / enrolment.
- Pedde et al., JAMA Netw Open 2024 (test scores, FILE full text): "0.005 [95% CI, -0.007 to 0.018] higher for RLA and -0.001 [95% CI, -0.011 to 0.010] lower for math"; pre-1990 buses "0.062 (95% CI, 0.050-0.074)" RLA and "0.025 (95% CI, 0.011-0.039)" math; buses requested 3.5 [2.6] vs 3.8 [3.0]; "We estimated more than 80% power to detect a difference in educational performance in RLA of 0.15 SDs."
- Austin, Heutel, Kreisman, NBER WP 25641 (FILE, full text; published EER version not opened): "retrofitting an entire fleet would raise ELA scores by 0.09 standard deviations"; "a typical retrofitting district improved 66 buses, or close to 19% of the bus fleet"; 0.017 SD ELA at 19%; math "only about one-half as large"; JAMA quotes math 0.009 SD (95% CI -0.002 to 0.020) at 19%. HEI quotes 0.03 pp attendance at 19% of fleet.
- 2022-round awards (matched electric or mixed rows, 371): buses per district mean 6.29, median 3 (quartiles 2 and 7.5). Fleet size is known for 280 (75%) from the adoption dataset field "2a Total number of buses" (WRI fleets dataset; NCES publishes no fleet size; no state source searched, NOT VERIFIED): median fleet 17, mean 94. Share of fleet replaced: median 16.7%, quartiles 8.5% and 33.3%, 10th and 90th percentiles 4.3% and 57.3%; 3.6% of districts got at least their whole fleet. Prioritised: median 16.7%.

## 5. Gate
| Bar | Numbers | Result |
|---|---|---|
| 1 matched prioritised selectees >= 95% | 382/388 = 98.45% | PASS |
| 2 usable for >= 70% of applicants in a post year | math 2024 1,365/1,931 = 70.69% (margin 0.7 pp); reading 2024 67.74%; 2025 under 63%; prioritised math 2024 69.08%; chronic absenteeism 0% (no post-year file) | PASS for one outcome-year only; FAIL for the rest |
| 5 benchmark >= 2 x half-width for at least one outcome | primary (declared before the half-widths were computed; Austin slope x median fleet share 0.1667): math 0.047 x 0.1667 = 0.00789 vs 2 x 0.02274 = 0.04548; reading 0.09 x 0.1667 = 0.0150 vs 2 x 0.01912 = 0.03824. Prioritised: 0.00789 vs 0.05218; 0.0150 vs 0.04146. Pedde ITT unscaled: 0.005 and -0.001 vs the same thresholds. | FAIL |
Variants: Pedde's pre-1990 subgroup (reading 0.062) would clear 2 x half-width (0.038 all; 0.041 prioritised); not primary because 2022-round eligibility was diesel buses of model year 2010 or older (Program Guide), so most replaced buses are far younger than pre-1990. Chronic absenteeism has no benchmark on its own scale; break-even: one pp of attendance would have to equal at least 43.8 pp of chronic absenteeism (Pedde 0.06 pp; half-width 1.314) or 99.8 (Austin 0.03 pp scaled to the median share).
Assumptions: (A1) SEDA cohort-standardised units, Austin z-scores and Pedde SEDA units treated as the same student-level SD scale. (A2) Austin's effect is linear in fleet share; whole-fleet slope is extrapolated beyond his average 19% (SD 14%); math slope derived as 0.009/0.19. (A3) An electric bus is assumed to cut exposure at least as much as a retrofit. (A4) Award share ignores later withdrawals (about 13% of selectees); intention-to-treat effects would be smaller. (A5) Pedde estimates used unscaled because no fleet data. (A6) Half-width is a null-distribution width for a district-level two-group comparison; it ignores the lottery's step structure and the winner/loser composition within real strata.

## Caveats and blocked items
- 2023-24 and 2024-25 chronic absenteeism: no downloadable district file (ED Data Express stops at 2022-23; AEI tracker has no bulk file and needs permission; state portals not compiled). Not worked around.
- Nature Sustainability full text not reachable; attendance pp figures are from the HEI report.
- Ambiguous and unmatched rows are listed, not assigned. Waitlist lists exclude dropped and ineligible applicants and a few selectees under review (earlier notes).
- Adoption-dataset gaps (14 non-electric awards, omissions) mean "no bus in dataset" is not the same as withdrawn.
- No recommendation is made.
